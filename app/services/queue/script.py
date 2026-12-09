MATCH_OR_QUEUE_SCRIPT = """
local queue_key = KEYS[1]
local queued_key = KEYS[2]
local active_key = KEYS[3]

local user_id = ARGV[1]
local user_gender = ARGV[2]
local user_search_gender = ARGV[3]

-- Проверяем, не находится ли пользователь в диалоге
if redis.call('SISMEMBER', active_key, user_id) == 1 then
    return { "already_active", "" }
end

-- Проверяем, не стоит ли уже пользователь в очереди
if redis.call('SISMEMBER', queued_key, user_id) == 1 then
    return { "already_queued", "" }
end

-- Проверяем, подходит ли пол собеседника
local function accepts(search_gender, actual_gender)
    return search_gender == "any"
        or (
            actual_gender ~= ""
            and search_gender == actual_gender
        )
end

-- Проверяем взаимную совместимость
local function compatible(
    user_gender,
    user_search_gender,
    partner_gender,
    partner_search_gender
)
    return accepts(user_search_gender, partner_gender)
        and accepts(partner_search_gender, user_gender)
end

-- Сколько пользователей было в очереди до начала поиска
local queue_length = redis.call('LLEN', queue_key)

-- Ищем подходящего собеседника
for i = 1, queue_length do
    local partner_id = redis.call('LPOP', queue_key)

    if not partner_id then
        break
    end

    -- Защита от самоматчинга
    if partner_id == user_id then
        redis.call('SREM', queued_key, partner_id)

    -- Пользователь уже находится в диалоге
    elseif redis.call('SISMEMBER', active_key, partner_id) == 1 then
        redis.call('SREM', queued_key, partner_id)

    -- Проверяем пол кандидата
    else
        local preference_key =
            'user:' .. partner_id .. ':preference'

        local partner_gender = redis.call(
            'HGET',
            preference_key,
            'gender'
        ) or ""

        local partner_search_gender = redis.call(
            'HGET',
            preference_key,
            'search_gender'
        ) or ""

        -- Если данные о поле отсутствуют,
        -- удаляем устаревшего пользователя из очереди
        if partner_gender == ""
            or partner_search_gender == "" then

            redis.call('SREM', queued_key, partner_id)

        -- Проверяем взаимную совместимость
        elseif compatible(
            user_gender,
            user_search_gender,
            partner_gender,
            partner_search_gender
        ) then

            redis.call('SREM', queued_key, partner_id)

            return { "matched", partner_id }

        -- Не подходят друг другу - возвращаем пользователя в конец очереди
        else
            redis.call('RPUSH', queue_key, partner_id)
        end
    end
end

-- Подходящего собеседника не нашли
redis.call('RPUSH', queue_key, user_id)
redis.call('SADD', queued_key, user_id)

return { "queued", "" }
"""

REMOVE_FROM_QUEUE_SCRIPT = """
local queue_key = KEYS[1]
local queue_set_key = KEYS[2]
local user_id = ARGV[1]
local lrem_count = tonumber(ARGV[2])

redis.call('LREM', queue_key, lrem_count, user_id)
redis.call('SREM', queue_set_key, user_id)

return 1
"""

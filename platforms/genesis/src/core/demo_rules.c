#include "demo_rules.h"

static const int16_t k_enemy_spawn_x[DEMO_TOTAL_ENEMIES] = {380, 660, 940};
static const int16_t k_enemy_trigger_x[DEMO_TOTAL_ENEMIES] = {120, 420, 700};

static int16_t abs_i16(int16_t v)
{
    return (v < 0) ? (int16_t)(-v) : v;
}

static int16_t clamp_i16(int16_t v, int16_t lo, int16_t hi)
{
    if (v < lo)
    {
        return lo;
    }
    if (v > hi)
    {
        return hi;
    }
    return v;
}

uint8_t core_demo_apply_damage(uint8_t hp, uint8_t dmg)
{
    return (hp > dmg) ? (uint8_t)(hp - dmg) : 0u;
}

int16_t core_demo_clamp_camera(int16_t player_x)
{
    int16_t target = (int16_t)(player_x - (DEMO_SCREEN_WIDTH / 2 - DEMO_HERO_WIDTH / 2));
    return clamp_i16(target, 0, DEMO_MAX_CAMERA_X);
}

bool core_demo_enemy_in_attack_range(int16_t ex, int16_t ey, int16_t px, int16_t py)
{
    int16_t dx = abs_i16((int16_t)(ex - px));
    /* Hero feet = py + 48, Enemy feet = ey + 32; same height when within 12 px */
    int16_t hero_feet = (int16_t)(py + 48);
    int16_t enemy_feet = (int16_t)(ey + 32);
    int16_t dy = abs_i16((int16_t)(hero_feet - enemy_feet));
    return (dx <= DEMO_ATTACK_RANGE) && (dy <= 12);
}

void core_demo_init(CoreDemoState *s)
{
    if (!s)
    {
        return;
    }

    s->player_x = 48;
    s->player_y = DEMO_GROUND_Y;
    s->player_vy = 0;
    s->camera_x = 0;
    s->player_hp = 8u;
    s->player_dir = 0u;
    s->player_action = DEMO_ACT_IDLE;
    s->anim_frame = 0u;
    s->anim_tick = 0u;

    s->walk_dist = 0u;
    s->run_dist = 0u;
    s->attack_timer = 0u;
    s->attack_hit_applied = false;
    s->hit_timer = 0u;
    s->on_ground = true;
    s->moves_done = 0u;

    s->item_active = true;
    s->item_x = 1080;
    s->item_y = 152;

    for (uint8_t i = 0u; i < DEMO_TOTAL_ENEMIES; i++)
    {
        s->enemies[i].active = false;
        s->enemies[i].defeated = false;
        s->enemies[i].x = k_enemy_spawn_x[i];
        s->enemies[i].y = DEMO_ENEMY_GROUND_Y;
        s->enemies[i].hp = 2u;
        s->enemies[i].dir = 1u;
        s->enemies[i].anim_tick = 0u;
        s->enemies[i].attack_timer = 0u;
        s->enemies[i].attack_cooldown = 0u;
        s->enemies[i].hit_timer = 0u;
        s->enemies[i].hit_applied = false;
    }

    s->next_spawn_idx = 0u;
    s->active_enemy_count = 0u;
    s->score = 0u;
    s->outcome = DEMO_OUTCOME_ONGOING;

    s->ev_player_hit = false;
    s->ev_enemy_hit = false;
    s->ev_enemy_defeated = false;
    s->ev_player_attack = false;
    s->ev_item_collected = false;
    s->ev_player_defeated = false;
}

static void try_spawn_enemies(CoreDemoState *s)
{
    while (s->next_spawn_idx < DEMO_TOTAL_ENEMIES &&
           s->active_enemy_count < DEMO_MAX_ACTIVE_ENEMIES)
    {
        uint8_t idx = s->next_spawn_idx;
        if (s->player_x < k_enemy_trigger_x[idx])
        {
            break;
        }
        s->enemies[idx].active = true;
        s->active_enemy_count++;
        s->next_spawn_idx++;
    }
}

static void update_player_pose(CoreDemoState *s)
{
    s->anim_tick++;
    switch (s->player_action)
    {
    case DEMO_ACT_IDLE:
        s->anim_frame = 0u;
        break;
    case DEMO_ACT_WALK:
        s->anim_frame = (uint8_t)(1u + ((s->anim_tick >> 2u) % 3u));
        break;
    case DEMO_ACT_RUN:
        s->anim_frame = (uint8_t)(4u + ((s->anim_tick >> 2u) & 1u));
        break;
    case DEMO_ACT_ATTACK:
        s->anim_frame = (s->attack_timer > 6u) ? 6u : 7u;
        break;
    case DEMO_ACT_JUMP:
        s->anim_frame = (s->player_vy < 0) ? 8u : 9u;
        break;
    case DEMO_ACT_HIT:
        s->anim_frame = 10u;
        break;
    case DEMO_ACT_DEATH:
    default:
        s->anim_frame = 11u;
        break;
    }
}

DemoOutcome core_demo_step(CoreDemoState *s, const CoreInputState *input)
{
    if (!s || !input)
    {
        return DEMO_OUTCOME_ONGOING;
    }

    s->ev_player_hit = false;
    s->ev_enemy_hit = false;
    s->ev_enemy_defeated = false;
    s->ev_player_attack = false;
    s->ev_item_collected = false;
    s->ev_player_defeated = false;

    if (s->outcome != DEMO_OUTCOME_ONGOING)
    {
        return s->outcome;
    }

    /* 1. Player movement & actions */
    bool running = (input->held & CORE_BTN_C) != 0u;
    int16_t speed = running ? 3 : 2;
    int16_t dx = 0;

    if (s->attack_timer == 0u)
    {
        if ((input->pressed & CORE_BTN_A) != 0u)
        {
            s->attack_timer = 12u;
            s->attack_hit_applied = false;
            s->ev_player_attack = true;
        }
        else if (s->on_ground && (input->pressed & CORE_BTN_B) != 0u)
        {
            s->player_vy = -9;
            s->on_ground = false;
        }
    }

    if ((input->held & CORE_BTN_LEFT) != 0u && s->attack_timer == 0u)
    {
        dx = (int16_t)(-speed);
        s->player_dir = 1u;
    }
    else if ((input->held & CORE_BTN_RIGHT) != 0u && s->attack_timer == 0u)
    {
        dx = speed;
        s->player_dir = 0u;
    }

    int16_t prev_x = s->player_x;
    s->player_x = clamp_i16((int16_t)(s->player_x + dx), 0, DEMO_MAX_PLAYER_X);
    uint16_t moved = (uint16_t)abs_i16((int16_t)(s->player_x - prev_x));

    if (s->on_ground && moved > 0u)
    {
        if (running)
        {
            s->run_dist = (uint16_t)(s->run_dist + moved);
            if (s->run_dist >= 32u)
            {
                s->moves_done |= DEMO_MOVE_RUN;
            }
        }
        else
        {
            s->walk_dist = (uint16_t)(s->walk_dist + moved);
            if (s->walk_dist >= 32u)
            {
                s->moves_done |= DEMO_MOVE_WALK;
            }
        }
    }

    /* Gravity & landing check for jump completion */
    if (!s->on_ground)
    {
        s->player_y = (int16_t)(s->player_y + s->player_vy);
        s->player_vy = (int16_t)(s->player_vy + 1);
        if (s->player_y >= DEMO_GROUND_Y)
        {
            s->player_y = DEMO_GROUND_Y;
            s->player_vy = 0;
            s->on_ground = true;
            s->moves_done |= DEMO_MOVE_JUMP;
        }
    }

    if (s->attack_timer > 0u)
    {
        s->attack_timer--;
        if (s->attack_timer == 0u)
        {
            s->moves_done |= DEMO_MOVE_ATTACK;
        }
    }

    if (s->hit_timer > 0u)
    {
        s->hit_timer--;
    }

    s->camera_x = core_demo_clamp_camera(s->player_x);

    /* 2. Collectible pickup (+100 score) */
    if (s->item_active && abs_i16((int16_t)(s->player_x - s->item_x)) < 24 &&
        abs_i16((int16_t)((s->player_y + 24) - s->item_y)) < 28)
    {
        s->item_active = false;
        s->score += DEMO_SCORE_ITEM;
        s->ev_item_collected = true;
    }

    /* 3. Enemy spawning & AI */
    try_spawn_enemies(s);

    bool player_damaged_this_frame = false;

    for (uint8_t i = 0u; i < DEMO_TOTAL_ENEMIES; i++)
    {
        DemoEnemy *e = &s->enemies[i];
        if (!e->active)
        {
            continue;
        }

        if (e->hit_timer > 0u)
        {
            e->hit_timer--;
        }
        if (e->attack_cooldown > 0u)
        {
            e->attack_cooldown--;
        }

        /* Facing towards player */
        e->dir = (s->player_x < e->x) ? 1u : 0u;

        /* Enemy attack or walk */
        if (e->attack_timer > 0u)
        {
            e->attack_timer--;
            if (e->attack_timer == 6u && !e->hit_applied &&
                core_demo_enemy_in_attack_range(e->x, e->y, s->player_x, s->player_y))
            {
                e->hit_applied = true;
                player_damaged_this_frame = true;
            }
        }
        else if (core_demo_enemy_in_attack_range(e->x, e->y, s->player_x, s->player_y))
        {
            if (e->attack_cooldown == 0u)
            {
                e->attack_timer = 14u;
                e->attack_cooldown = 28u;
                e->hit_applied = false;
            }
        }
        else
        {
            int16_t step = (s->player_x < e->x) ? -1 : 1;
            e->x = clamp_i16((int16_t)(e->x + step), 0, DEMO_MAX_ENEMY_X);
        }

        /* Player attack hitting enemy (CA-10.4.2 allows mutual hit in same frame) */
        if (s->attack_timer > 0u && !s->attack_hit_applied &&
            abs_i16((int16_t)(e->x - s->player_x)) <= DEMO_HERO_ATTACK_RANGE &&
            abs_i16((int16_t)((s->player_y + 48) - (e->y + 32))) <= 16)
        {
            bool facing_ok = (s->player_dir == 0u && e->x >= s->player_x - 8) ||
                             (s->player_dir == 1u && e->x <= s->player_x + 8);
            if (facing_ok)
            {
                s->attack_hit_applied = true;
                e->hp = core_demo_apply_damage(e->hp, 1u);
                e->hit_timer = 8u;
                s->ev_enemy_hit = true;
                if (e->hp == 0u)
                {
                    e->active = false;
                    e->defeated = true;
                    if (s->active_enemy_count > 0u)
                    {
                        s->active_enemy_count--;
                    }
                    s->score += DEMO_SCORE_ENEMY;
                    s->ev_enemy_defeated = true;
                }
            }
        }

        e->anim_tick++;
    }

    /* 4. Evaluation order: Damage -> Defeat -> Completion (CA-10.6.3) */
    if (player_damaged_this_frame)
    {
        s->player_hp = core_demo_apply_damage(s->player_hp, 1u);
        s->hit_timer = 10u;
        s->ev_player_hit = true;
    }

    if (s->player_hp == 0u)
    {
        s->player_action = DEMO_ACT_DEATH;
        s->outcome = DEMO_OUTCOME_DEFEAT;
        s->ev_player_defeated = true;
        update_player_pose(s);
        return s->outcome;
    }

    if ((s->moves_done & DEMO_ALL_MOVES) == DEMO_ALL_MOVES)
    {
        s->outcome = DEMO_OUTCOME_COMPLETE;
        update_player_pose(s);
        return s->outcome;
    }

    /* Choose player animation action */
    if (s->hit_timer > 0u)
    {
        s->player_action = DEMO_ACT_HIT;
    }
    else if (s->attack_timer > 0u)
    {
        s->player_action = DEMO_ACT_ATTACK;
    }
    else if (!s->on_ground)
    {
        s->player_action = DEMO_ACT_JUMP;
    }
    else if (moved > 0u)
    {
        s->player_action = running ? DEMO_ACT_RUN : DEMO_ACT_WALK;
    }
    else
    {
        s->player_action = DEMO_ACT_IDLE;
    }

    update_player_pose(s);
    return s->outcome;
}

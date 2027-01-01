import math
import random
import pygame


def vec_sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def vec_len(v):
    return math.hypot(v[0], v[1])


def vec_norm(v):
    d = math.hypot(v[0], v[1])
    if d < 1e-6:
        return (1.0, 0.0)
    return (v[0] / d, v[1] / d)


def solve_two_bone_ik(root, target, l1, l2, bend_sign=1.0):
    dx = target[0] - root[0]
    dy = target[1] - root[1]
    dist = max(1e-4, min(l1 + l2 - 0.5, math.hypot(dx, dy)))
    base_angle = math.atan2(dy, dx)

    cos_a = max(-1.0, min(1.0, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)))
    joint_angle = base_angle + bend_sign * math.acos(cos_a)

    joint = (root[0] + math.cos(joint_angle) * l1, root[1] + math.sin(joint_angle) * l1)
    end = (root[0] + math.cos(base_angle) * dist, root[1] + math.sin(base_angle) * dist)
    return joint, end


def make_gradient_background(w, h):
    surf = pygame.Surface((w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(6 + 14 * (t ** 1.6))
        g = int(8 + 22 * (t ** 1.4))
        b = int(38 + 92 * (1.0 - abs(t - 0.52) * 1.4))
        b = max(24, min(145, b))
        pygame.draw.line(surf, (r, g, b), (0, y), (w, y))
    return surf


def draw_hand(surface, pos, dir_vec, color, width=2):
    nx, ny = vec_norm(dir_vec)
    angle = math.atan2(ny, nx)
    for spread in (-0.55, -0.25, 0.0, 0.25, 0.55):
        a = angle + spread
        tip = (pos[0] + math.cos(a) * 10, pos[1] + math.sin(a) * 10)
        pygame.draw.line(surface, color, pos, tip, width)


def spawn_food(w, h, margin=60):
    return (random.randint(margin, w - margin), random.randint(margin, h - margin))


def create_snake(w, h, count=58, spacing=8.5):
    spine = [(w * 0.5 - i * spacing, h * 0.5) for i in range(count)]
    limb_indices = [10, 20, 31, 42]
    limb_reach = 68.0
    limbs = []
    for idx in limb_indices:
        bx, by = spine[idx]
        for side in (-1.0, 1.0):
            limbs.append({
                "idx": idx,
                "side": side,
                "foot": (bx + side * 42, by),
                "step_from": (bx + side * 42, by),
                "step_to": (bx + side * 42, by),
                "step_t": 1.0,
            })
    return spine, limbs, limb_reach


def main():
    pygame.init()
    w, h = 1100, 720
    screen = pygame.display.set_mode((w, h))
    pygame.display.set_caption("Cursor Skeletal Snake Game")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 22)
    small_font = pygame.font.SysFont("consolas", 16)

    bg = make_gradient_background(w, h)
    glow_layer = pygame.Surface((w, h), pygame.SRCALPHA)

    spacing = 8.5
    max_segments = 140
    spine, limbs, limb_reach = create_snake(w, h, count=58, spacing=spacing)
    food = spawn_food(w, h)

    score = 0
    combo = 0
    last_eat_time = 0.0
    time_acc = 0.0
    step_trigger = 46.0
    running = True

    while running:
        dt = min(0.05, clock.tick(60) / 1000.0)
        time_acc += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    spine, limbs, limb_reach = create_snake(w, h, count=58, spacing=spacing)
                    food = spawn_food(w, h)
                    score = 0
                    combo = 0

        mx, my = pygame.mouse.get_pos()

        # 1. Head follows cursor
        hx, hy = spine[0]
        to_mouse = (mx - hx, my - hy)
        dist_mouse = vec_len(to_mouse)
        if dist_mouse > 2.0:
            speed = min(600.0, max(140.0, dist_mouse * 4.5))
            dir_m = (to_mouse[0] / dist_mouse, to_mouse[1] / dist_mouse)
            nx_h, ny_h = max(18, min(w - 18, hx + dir_m[0] * speed * dt)), max(18, min(h - 18, hy + dir_m[1] * speed * dt))
            spine[0] = (nx_h, ny_h)

        # 2. Spine constraints + slither wave
        num_segments = len(spine)
        for i in range(1, num_segments):
            prev_x, prev_y = spine[i - 1]
            cur_x, cur_y = spine[i]
            dx, dy = prev_x - cur_x, prev_y - cur_y
            d = max(1e-5, math.hypot(dx, dy))
            tx, ty = dx / d, dy / d
            nx, ny = -ty, tx

            target_x = prev_x - tx * spacing
            target_y = prev_y - ty * spacing

            wave = math.sin(time_acc * 7.0 - i * 0.28) * 1.35
            target_x += nx * wave
            target_y += ny * wave

            spine[i] = (
                cur_x + (target_x - cur_x) * 0.68,
                cur_y + (target_y - cur_y) * 0.68,
            )

        # 3. Food collision -> score + tail growth
        hx, hy = spine[0]
        if math.hypot(food[0] - hx, food[1] - hy) < 24:
            if time_acc - last_eat_time < 4.0:
                combo += 1
            else:
                combo = 1
            last_eat_time = time_acc
            score += 10 * combo
            if len(spine) < max_segments:
                tail_x, tail_y = spine[-1]
                for _ in range(4):
                    if len(spine) < max_segments:
                        spine.append((tail_x, tail_y))
            food = spawn_food(w, h)

        # 4. Draw background + clear glow
        screen.blit(bg, (0, 0))
        glow_layer.fill((0, 0, 0, 0))

        # Food orb (pulsing)
        pulse = 10 + math.sin(time_acc * 8.0) * 3.0
        pygame.draw.circle(glow_layer, (80, 220, 255, 110), (int(food[0]), int(food[1])), int(pulse * 2.1))
        pygame.draw.circle(screen, (180, 250, 255), (int(food[0]), int(food[1])), int(pulse))

        # 5. Tangents, spine & ribs
        tangents = []
        for i in range(num_segments):
            if i == 0:
                t = vec_norm(vec_sub(spine[0], spine[1]))
            elif i == num_segments - 1:
                t = vec_norm(vec_sub(spine[i - 1], spine[i]))
            else:
                t = vec_norm(vec_sub(spine[i - 1], spine[i + 1]))
            tangents.append(t)

        pygame.draw.lines(screen, (230, 240, 255), False, spine, 3)
        pygame.draw.lines(glow_layer, (110, 145, 255, 95), False, spine, 10)

        for i in range(1, num_segments - 1):
            tx, ty = tangents[i]
            nx, ny = -ty, tx

            if i < 8:
                rib_len = 8 + i * 2.5
            elif i < 45:
                rib_len = 34 * math.sin(math.pi * (i - 6) / 52.0) + 6
            else:
                rib_len = max(2.0, 14 * (1.0 - (i - 45) / max(1, num_segments - 45)))

            p = spine[i]
            left_tip = (p[0] + nx * rib_len - tx * (rib_len * 0.22), p[1] + ny * rib_len - ty * (rib_len * 0.22))
            right_tip = (p[0] - nx * rib_len - tx * (rib_len * 0.22), p[1] - ny * rib_len - ty * (rib_len * 0.22))

            pygame.draw.line(screen, (215, 230, 255), p, left_tip, 2)
            pygame.draw.line(screen, (215, 230, 255), p, right_tip, 2)
            pygame.draw.line(glow_layer, (120, 155, 255, 60), p, left_tip, 5)
            pygame.draw.line(glow_layer, (120, 155, 255, 60), p, right_tip, 5)

        # 6. IK limbs
        for limb in limbs:
            anchor = spine[limb["idx"]]
            tx, ty = tangents[limb["idx"]]
            nx, ny = -ty * limb["side"], tx * limb["side"]

            ideal_foot = (
                anchor[0] + nx * (limb_reach * 0.72) + tx * 14,
                anchor[1] + ny * (limb_reach * 0.72) + ty * 14,
            )

            if limb["step_t"] >= 1.0 and vec_len(vec_sub(ideal_foot, limb["foot"])) > step_trigger:
                limb["step_from"] = limb["foot"]
                limb["step_to"] = ideal_foot
                limb["step_t"] = 0.0

            if limb["step_t"] < 1.0:
                limb["step_t"] = min(1.0, limb["step_t"] + dt * 6.5)
                u = limb["step_t"]
                smooth_u = u * u * (3 - 2 * u)
                lift = math.sin(u * math.pi) * 16.0
                limb["foot"] = (
                    limb["step_from"][0] + (limb["step_to"][0] - limb["step_from"][0]) * smooth_u + nx * lift,
                    limb["step_from"][1] + (limb["step_to"][1] - limb["step_from"][1]) * smooth_u + ny * lift,
                )

            elbow, hand = solve_two_bone_ik(
                anchor,
                limb["foot"],
                l1=limb_reach * 0.56,
                l2=limb_reach * 0.56,
                bend_sign=limb["side"],
            )

            pygame.draw.line(screen, (238, 244, 255), anchor, elbow, 2)
            pygame.draw.line(screen, (238, 244, 255), elbow, hand, 2)
            pygame.draw.circle(screen, (255, 255, 255), (int(elbow[0]), int(elbow[1])), 3)
            draw_hand(screen, hand, vec_sub(hand, elbow), (220, 235, 255), width=2)

            pygame.draw.line(glow_layer, (130, 165, 255, 70), anchor, elbow, 6)
            pygame.draw.line(glow_layer, (130, 165, 255, 70), elbow, hand, 6)

        # Head jaw accent
        head_t = tangents[0]
        head_n = (-head_t[1], head_t[0])
        jaw_l = (hx + head_t[0] * 18 + head_n[0] * 10, hy + head_t[1] * 18 + head_n[1] * 10)
        jaw_r = (hx + head_t[0] * 18 - head_n[0] * 10, hy + head_t[1] * 18 - head_n[1] * 10)
        pygame.draw.line(screen, (255, 255, 255), spine[0], jaw_l, 3)
        pygame.draw.line(screen, (255, 255, 255), spine[0], jaw_r, 3)

        # 7. Composite glow + HUD
        screen.blit(glow_layer, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

        hud_text = font.render(f"Score: {score}   Segments: {len(spine)}   Combo: x{max(1, combo)}", True, (235, 245, 255))
        tip_text = small_font.render("Move cursor to steer  |  R: Reset  |  ESC: Quit", True, (170, 195, 235))
        screen.blit(hud_text, (20, 16))
        screen.blit(tip_text, (20, 44))

        pygame.display.flip()


if __name__ == "__main__":
    main()

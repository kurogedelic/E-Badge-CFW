/* A ball bouncing inside the round screen. Button 1: change speed, button 2: change colour. */
#define BALL_R 14
#define WALL   ((120 - BALL_R) * 16)     /* positions are in 1/16 pixel */

static lv_obj_t *bo_ball;
static int bo_x, bo_y, bo_vx = 37, bo_vy = 23, bo_speed = 1, bo_col;

static void bo_color(void)
{
    static const u8 c[4][3] = {{255,255,255}, {255,90,60}, {80,220,120}, {80,150,255}};
    lv_obj_set_style_bg_color(bo_ball, lv_color_make(c[bo_col][0], c[bo_col][1], c[bo_col][2]), 0);
}

static void example_start(lv_obj_t *scr)
{
    bo_ball = lv_obj_create(scr);
    lv_obj_remove_style_all(bo_ball);
    lv_obj_set_size(bo_ball, BALL_R * 2, BALL_R * 2);
    lv_obj_set_style_radius(bo_ball, LV_RADIUS_CIRCLE, 0);
    lv_obj_set_style_bg_opa(bo_ball, LV_OPA_COVER, 0);
    lv_obj_center(bo_ball);
    bo_color();
}

static void example_button(int n)
{
    if (n == 1) {
        bo_speed = bo_speed % 3 + 1;
    } else {
        bo_col = (bo_col + 1) % 4;
        bo_color();
    }
}

static void example_tick(u32 ms)
{
    static u32 last;
    if (ms - last < 16) return;
    last = ms;
    for (int i = 0; i < bo_speed; i++) {
        bo_x += bo_vx;
        bo_y += bo_vy;
        int rr = bo_x * bo_x + bo_y * bo_y;
        int dot = bo_x * bo_vx + bo_y * bo_vy;
        if (rr > WALL * WALL && dot > 0) {      /* hit the edge: reflect about the radius */
            bo_vx -= 2 * dot * bo_x / rr;
            bo_vy -= 2 * dot * bo_y / rr;
        }
    }
    lv_obj_align(bo_ball, LV_ALIGN_CENTER, bo_x / 16, bo_y / 16);
}

/* Colour test: colour bars, gradients, then solid screens. Button 1: next, button 2: back. */
#define PAGES 7
static lv_obj_t *ct_root;
static int ct_page;

static lv_obj_t *ct_rect(int x, int y, int w, int h, lv_color_t c)
{
    lv_obj_t *o = lv_obj_create(ct_root);
    lv_obj_remove_style_all(o);
    lv_obj_set_pos(o, x, y);
    lv_obj_set_size(o, w, h);
    lv_obj_set_style_bg_color(o, c, 0);
    lv_obj_set_style_bg_opa(o, LV_OPA_COVER, 0);
    return o;
}

static void ct_draw(void)
{
    static const u8 bar[8][3] = {{255,255,255}, {255,255,0}, {0,255,255}, {0,255,0},
                                 {255,0,255}, {255,0,0}, {0,0,255}, {0,0,0}};
    static const u8 end[4][3] = {{255,0,0}, {0,255,0}, {0,0,255}, {255,255,255}};
    static const u8 solid[5][3] = {{255,0,0}, {0,255,0}, {0,0,255}, {255,255,255}, {0,0,0}};
    lv_obj_clean(ct_root);
    if (ct_page == 0) {
        for (int i = 0; i < 8; i++)
            ct_rect(i * 30, 0, 30, 240, lv_color_make(bar[i][0], bar[i][1], bar[i][2]));
    } else if (ct_page == 1) {
        for (int i = 0; i < 4; i++) {
            lv_obj_t *o = ct_rect(0, i * 60, 240, 60, lv_color_black());
            lv_obj_set_style_bg_grad_color(o, lv_color_make(end[i][0], end[i][1], end[i][2]), 0);
            lv_obj_set_style_bg_grad_dir(o, LV_GRAD_DIR_HOR, 0);
        }
    } else {
        const u8 *c = solid[ct_page - 2];
        ct_rect(0, 0, 240, 240, lv_color_make(c[0], c[1], c[2]));
    }
}

static void example_start(lv_obj_t *scr)
{
    ct_root = scr;
    ct_draw();
}

static void example_button(int n)
{
    ct_page = (ct_page + (n == 1 ? 1 : PAGES - 1)) % PAGES;
    ct_draw();
}

static void example_tick(u32 ms)
{
    (void)ms;
}

/* The smallest one: text, button counts, uptime and battery voltage. */
static lv_obj_t *he_label;
static int he_n1, he_n2;

static void example_start(lv_obj_t *scr)
{
    he_label = lv_label_create(scr);
    lv_obj_set_style_text_color(he_label, lv_color_white(), 0);
    lv_obj_set_style_text_align(he_label, LV_TEXT_ALIGN_CENTER, 0);
    lv_label_set_text(he_label, "hello");
    lv_obj_center(he_label);
}

static void example_button(int n)
{
    if (n == 1) he_n1++;
    else he_n2++;
}

static void example_tick(u32 ms)
{
    static u32 last;
    extern u16 get_vbat_value(void);
    if (ms - last < 250) return;
    last = ms;
    lv_label_set_text_fmt(he_label, "hello\nup %lu s\n%u mV\nbutton 1: %d\nbutton 2: %d",
                          (unsigned long)(ms / 1000), get_vbat_value(), he_n1, he_n2);
}

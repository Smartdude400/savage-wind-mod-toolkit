#include "botw.h"
/* Runs inside the game. BOX[n] can be read from outside while testing:  python kit.py mem box1 4 */
static u32 frame;
/* once per frame, on the thread that updates the screens */
void c_frame(u64 a){
    FN(void,0xe67a14,u64)(a);               /* what the game itself does here */
    BOX[200/8]=++frame;                     /* a sign of life */
    /* examples:
       if(frame%600==0) give("Item_Fruit_A",1);
       u64 hud=screen(37); if(hud) set_text(LAYOUT(hud),"T_SomePane_00","Hello");
       if(player()&&button(BTN_THROW)) ...
    */
}

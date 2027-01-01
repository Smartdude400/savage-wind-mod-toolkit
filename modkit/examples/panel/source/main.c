#include "botw.h"
static int put(char*o,f32 v){ int j=0; if(v<0){ o[j++]='-'; v=-v; } return j+number(o+j,(int)(v+.5f)); }
void c_frame(u64 a){
    FN(void,0xe67a14,u64)(a);                                  /* what the game itself does here */
    u64 s=screen(37); if(!s||!LAYOUT(s)) return; u64 box=pane(s,"N_Example_00"); if(!box) return;
    f32*m=playing()?link_place():0; show(box,m!=0); if(!m) return;
    static int x,y,z; if(x==(int)m[3]&&y==(int)m[7]&&z==(int)m[11]) return; x=(int)m[3]; y=(int)m[7]; z=(int)m[11];      /* only write when something changed */
    char t[48]; int k=put(t,m[3]); t[k++]=' '; t[k++]=' '; k+=put(t+k,m[7]); t[k++]=' '; t[k++]=' '; put(t+k,m[11]); set_text(LAYOUT(s),"T_Example_00",t); BOX[25]++;
}

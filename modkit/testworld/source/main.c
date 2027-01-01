#include "botw.h"
/* Does what the kit asks for: it writes an order into 'box' (its address is in BOX[8]; the first ones belong to the hooks) and sets 'go'. */
typedef struct { volatile u32 go,done,result,op; f32 at[3],turn[3]; s32 n; u32 still; char name[64]; char gear[3][48]; } Order;
enum { SPAWN=1,GIVE,EQUIP,LIST }; static struct { char name[40]; s32 kind,used; } bag[256];      /* LIST: the whole inventory in order; BOX[11] */ static Order box; static u32 frame;
static int create(const Order*o){                              /* like spawn() in botw.h, also with a direction and 'stays where it is' */
    struct { u64 vt,none; u8 list[0xc8]; } p; p.vt=AT(u64,MAIN,0x1d664b0)+0x10; p.none=0; FN(void,0x112615c,void*)(p.list);
    Str k=str("@P"),r=str("@R"),f=str("IsFixedPlace"); FN(void,0x1126168,void*,const void*,Str*,s32,s32)(p.list,o->at,&k,12,4); FN(void,0x1126168,void*,const void*,Str*,s32,s32)(p.list,o->turn,&r,12,4);
    if(o->still) FN(void,0x15365ec,void*,u32,Str*)(&p,1,&f);
    static const char*const E[3]={"EquipItem1","EquipItem2","EquipItem3"}; for(int i=0;i<3&&o->gear[i][0];i++){ Str a=str(E[i]),v=str(o->gear[i]); FN(void,0x589948,void*,Str*,Str*)(p.list,&v,&a); }
    return FN(u32,0x1535b10,u64,const char*,u64,u64,void*,u64,u32)(AT(u64,AT(u64,MAIN,0x1d66550),0),o->name,AT(u64,AT(u64,AT(u64,MAIN,0x1d66558),0),0x28),0,&p,0,1)&1;
}
static int equip(const char*n){                                /* the newest item with this name goes into Link's hand or on his back */
    Item*it=0; for(Item*i=item_next(0);i;i=item_next(i)) if(same(i->name.s,n)) it=i;
    u64 p=player(); if(!it||!p) return 0;
    for(Item*i=item_next(0);i;i=item_next(i)) if(i->type==it->type) i->equipped=0;
    it->equipped=1; Str from=str("PauseMenuDataMgr_FromSaveData"); FN(void,0xe88fb0,Item*,Str*)(it,&from); return 1;
}
void c_tools(u64 a){
    FN(void,0xe68a24,u64)(a); BOX[8]=(u64)&box; BOX[11]=(u64)bag; BOX[9]=++frame; BOX[10]=playing(); if(!box.go||!playing()) return;
    int r=0; if(box.op==SPAWN) r=create(&box); if(box.op==GIVE){ give(box.name,box.n); r=item_find(box.name)!=0; } if(box.op==EQUIP) r=equip(box.name);
    if(box.op==LIST){ for(Item*i=item_next(0);i&&r<256;i=item_next(i),r++){ int k=0; const char*n=i->name.s; while(n&&n[k]&&k<39){ bag[r].name[k]=n[k]; k++; } bag[r].name[k]=0; bag[r].kind=i->type; bag[r].used=i->equipped; } }
    box.result=r; box.go=0; box.done++;
}

/* Helpers for programs that run inside Breath of the Wild 1.9.0 (Savage Wind). Addresses: python kit.py site <word> */
#pragma once
typedef unsigned long long u64; typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef int s32; typedef float f32;
#define MAIN 0x7000000000ull                                  /* where the game's program starts */
#define AT(T,p,o) (*(T*)((u64)(p)+(o)))                       /* a value of type T at p+o */
#define FN(R,a,...) ((R(*)(__VA_ARGS__))(MAIN+(a)))           /* a routine of the game: FN(return type, address, argument types)(arguments) */
#define BOX ((volatile u64*)(MAIN+BOX_AT))                    /* 32 values of your own; the first ones hold the hook table. Free: 25 to 31 */
typedef struct { u64 vt; const char* s; } Str;                /* the game's text type */
static inline Str str(const char* s){ Str r={AT(u64,MAIN,0x1d66260)+0x10,s}; return r; }
static inline int same(const char*a,const char*b){ if(!a||!b) return 0; while(*a&&*a==*b){a++;b++;} return *a==*b; }
/* the pouch: a ring of links. value = count, or durability x 100 for weapons */
typedef struct Item { u64 vt; u64 prev,next; s32 type,use,value; u8 equipped,have; u8 pad[2]; Str name; } Item;
enum { T_SWORD,T_BOW,T_ARROW,T_SHIELD,T_HEAD,T_UPPER,T_LOWER,T_MATERIAL,T_FOOD,T_KEY };
static inline u64 pouch(void){ u64 p=AT(u64,MAIN,0x1d67af0); return p?*(u64*)p:0; }
static inline Item* item_next(Item*i){ u64 m=pouch(); if(!m||!AT(s32,m,0x78)) return 0; u64 n=i?i->next:AT(u64,m,0x70); return n==m+0x68||!n?0:(Item*)(n-8); }      /* start with 0 */
static inline Item* item_find(const char*n){ for(Item*i=item_next(0);i;i=item_next(i)) if(same(i->name.s,n)) return i; return 0; }
static inline Item* item_equipped(int type){ for(Item*i=item_next(0);i;i=item_next(i)) if(i->type==type&&i->equipped) return i; return 0; }
static inline void give(const char*n,s32 value){ u64 m=pouch(); Str s=str(n); if(m) FN(void,0xd921bc,u64,Str*,s32,u64)(m,&s,value,0); }                        /* also works for new actors of a mod */
/* Link */
static inline u64 player(void){ u64 p=AT(u64,MAIN,0x1e13ed0); return p?FN(u64,0xcc6fd0,u64)(p):0; }
enum { BTN_BOW=0x12, BTN_THROW=0x1c };                        /* actions, not buttons; more: read masks at main+0x16d89b4 */
static inline int button(u32 action){ u64 p=player(); return p&&(FN(u32,0xd16f0c,u64,u32)(AT(u64,p,0x17d0),action)&1); }        /* held */
static inline int pressed(u32 action){ u64 p=player(); return p&&(FN(u32,0xd16f74,u64,u32)(AT(u64,p,0x17d0),action)&1); }       /* just pressed */
static inline u64 equipment(u32 slot){ u64 p=player(); return p?FN(u64,0x570128,u64,u32)(p,slot):0; }                        /* the actor in Link's hand/back: 0 weapon, 2 bow */
static inline int in_hand(u32 slot){ u64 p=player(); return p&&(FN(u32,0xaa6370,u64,u32)(p,slot)&1); }                        /* 0 while a bow is shooting! */
static inline void link_motion(const char*as){ u64 p=player(); if(p) FN(void,0xcc80c8,u64,const char*,f32,u32)(p,as,-1.f,0); }
static inline void sound_event(u64 actor,const char*event){ if(actor) FN(void,0x159f00c,u64,const char*,u32,u64)(actor,event,1,0); }     /* an event of the actor's sound user (SLink) */
/* screens: 37 = main display, 46 = pause menu. Only from code that runs on the screen thread (c_frame of the template) */
static inline u64 screen(u32 i){ u64 m=AT(u64,MAIN,0x1e374b8); if(!m||AT(u32,m,0x28)<=i) return 0; return AT(u64,AT(u64,m,0x30),8*i); }
#define LAYOUT(scr) AT(u64,scr,0x30)
static inline u64 pane(u64 scr,const char*n){ return FN(u64,0xf6f800,u64,const char*)(scr,n); }
static inline u64 part(u64 scr,const char*n){ return FN(u64,0xf6f830,u64,const char*)(scr,n); }                               /* a sub-layout (prt1), usable as layout */
static inline void set_text(u64 layout,const char*pane,const char*s){ Str a=str(pane),b=str(s); FN(void,0xe849a0,u64,Str*,Str*)(layout,&a,&b); }      /* the pane needs the text id "@<pane name>" */
#define PANE_X(p) AT(f32,p,0x30)
#define PANE_Y(p) AT(f32,p,0x34)
#define PANE_W(p) AT(f32,p,0x50)
#define PANE_H(p) AT(f32,p,0x54)
#define PANE_UV(p) AT(f32*,p,0x100)                           /* picture panes: 8 numbers, top left, top right, bottom left, bottom right */
static inline void show(u64 p,int on){ if(p) AT(u8,p,0x58)=(AT(u8,p,0x58)&~1)|(on!=0); }
/* a clock that follows the game's own time: static f32 t[3]={0,0,1}; tick(t); t[0] counts 1/30 s */
static inline void tick(f32*t){ FN(void,0x151cfe8,f32*)(t); }
static inline int number(char*o,int n){ char t[12]; int k=0,j=0; if(n<0) n=0; do t[k++]='0'+n%10; while(n/=10); while(k) o[j++]=t[--k]; o[j]=0; return j; }
/* the world */
static inline int playing(void){ return !AT(u32,MAIN,0x1e1611c)&&player(); }                                                 /* 0 in the inventory, on the map and while loading */
static inline f32* link_place(void){ u64 p=player(); return p?(f32*)(p+0x398):0; }                                           /* 3 x 4 numbers: position in [3] [7] [11], the way Link looks in [2] [6] [10] */
/* creates any actor (monster, animal, object) at x y z. gear: up to 3 names of weapons it carries, or 0. Do it once, not every frame */
static inline int spawn(const char*name,const f32*xyz,const char*const*gear){
    struct { u64 vt,none; u8 list[0xc8]; } p; p.vt=AT(u64,MAIN,0x1d664b0)+0x10; p.none=0; FN(void,0x112615c,void*)(p.list); Str k=str("@P"); FN(void,0x1126168,void*,const void*,Str*,s32,s32)(p.list,xyz,&k,12,4);
    static const char*const E[3]={"EquipItem1","EquipItem2","EquipItem3"}; for(int i=0;gear&&i<3&&gear[i];i++){ Str a=str(E[i]),v=str(gear[i]); FN(void,0x589948,void*,Str*,Str*)(p.list,&v,&a); }
    return FN(u32,0x1535b10,u64,const char*,u64,u64,void*,u64,u32)(AT(u64,AT(u64,MAIN,0x1d66550),0),name,AT(u64,AT(u64,AT(u64,MAIN,0x1d66558),0),0x28),0,&p,0,1)&1;
}

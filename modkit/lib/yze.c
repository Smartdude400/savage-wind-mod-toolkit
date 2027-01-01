/* packs data the way the game expects (Yaz0) */
int _fltused=0; int __stdcall _DllMainCRTStartup(void*a,unsigned b,void*c){return 1;}
static int head[65536],prev[1<<26];                 /* up to 64 MB */
__declspec(dllexport) int yze(const unsigned char*s,int n,unsigned char*o){
    if(n>1<<26) return -1; for(volatile int k=0;k<65536;k++) head[k]=-1; int i=0,w=0;
    #define H(p) ((s[p]*2654435761u>>8^s[(p)+1]*40503u^s[(p)+2]*31u)&65535)
    #define ADD(p) if((p)+2<n){ int h=H(p); prev[p]=head[h]; head[h]=p; }
    while(i<n){
        int c=w++; o[c]=0;
        for(int b=7;b>=0&&i<n;b--){
            int best=0,at=0;
            if(i+2<n) for(int p=head[H(i)],k=0;p>=0&&i-p<=4096&&k<48;p=prev[p],k++){ int m=n-i<273?n-i:273,l=0; if(best&&s[p+best]!=s[i+best]) continue; while(l<m&&s[p+l]==s[i+l]) l++; if(l>best){ best=l; at=p; if(l==m) break; } }
            if(best>=3){ int d=i-at-1; if(best<18){ o[w++]=(best-2)<<4|d>>8; o[w++]=d; } else { o[w++]=d>>8; o[w++]=d; o[w++]=best-18; } for(int k=0;k<best;k++){ ADD(i) i++; } }
            else { o[c]|=1<<b; ADD(i) o[w++]=s[i++]; }
        }
    }
    return w;
}

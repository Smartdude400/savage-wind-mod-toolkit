typedef unsigned char u8; typedef unsigned long long U;
int _fltused=0; int __stdcall _DllMainCRTStartup(void*a,unsigned b,void*c){return 1;}
__declspec(dllexport) U yz(const u8*d,U n,volatile u8*b,U m){U o=0,p=16;while(o<m&&p<n){u8 c=d[p++];for(int i=0;i<8&&o<m&&p<n;i++){if(c&(0x80>>i))b[o++]=d[p++];else{if(p+1>=n)return o;U a=d[p],e=d[p+1];p+=2;U k=((a&15)<<8|e)+1,l=a>>4;if(!l){if(p>=n)return o;l=d[p++]+18;}else l+=2;if(k>o)return o;while(l--&&o<m){b[o]=b[o-k];o++;}}}}return o;}

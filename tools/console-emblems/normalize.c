/* Local display-only normalization. No identity, role, network or score writes. */
static const char badge[] = "[actor:world/common/ui/menuuplay/uplay_uniticon.act]";
static const char newBadge[] = "[actor:world/common/ui/menuuplay/rlps_vip_badge.act]";
static const char peach[] = "[C:FFFFB077]";
static const char reset[] = "[C:]";
#define B ((unsigned)sizeof(badge)-1)
static int eq(const char *a,const char *b,unsigned n) {for(unsigned i=0;i<n;i++) if(a[i]!=b[i])return 0;return 1;}
static int hex(char c){return (c>='0'&&c<='9')||(c>='a'&&c<='f')||(c>='A'&&c<='F');}
static int color(const char *s,unsigned n){if(n<12||!eq(s,"[C:",3)||s[11]!=']')return 0;for(unsigned i=3;i<11;i++)if(!hex(s[i]))return 0;return 1;}
static void put(char **p,const char *s,unsigned n){for(unsigned i=0;i<n;i++)*(*p)++=s[i];}
__attribute__((visibility("hidden"))) unsigned normalize(const char *s,unsigned n,char *out){
 if(!s||!out||n<=B||n>240||s[n]!=0)return 0;
 unsigned start=0,end=n;int custom=0;
 if(eq(s,badge,B)){
  start=B;while(start<end&&s[start]==' ')start++;
 }else if(n>B+17&&color(s,n)&&eq(s+12,"DEV ",4)&&s[n-B-1]==' '&&eq(s+n-B,badge,B)){
  end=n-B-1;
 }else return 0;
 if(start>=end)return 0;
 const char *name=s+start;unsigned len=end-start;
 if(color(name,len)){
  if(len<=16||!eq(name+len-4,reset,4))return 0;
  custom=1;
  for(unsigned i=12;i<len-4;i++)if(name[i]=='['||name[i]==']'||(unsigned char)name[i]<32)return 0;
 }else{
  for(unsigned i=0;i<len;i++)if(name[i]=='['||name[i]==']'||(unsigned char)name[i]<32)return 0;
  if(name[0]=='+'||name[0]=='-'||name[0]==' ')return 0;
 }
 char *p=out;
 put(&p,newBadge,(unsigned)sizeof(newBadge)-1);*p++=' ';
 if(!custom)put(&p,peach,12);
 put(&p,name,len);
 if(!custom)put(&p,reset,4);
 *p=0;return (unsigned)(p-out);
}

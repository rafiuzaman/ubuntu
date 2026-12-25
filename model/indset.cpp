
// airtime share of each router: independent-set model of CSMA, weight r per sending router, relative to a router alone (r/(1+r))
#include <cstdint>
#include <unordered_map>
#include <vector>
typedef uint64_t U; static U N[64]; static double r; static std::unordered_map<U,double> M;
static double Z(U s){ if(!s)return 1; auto it=M.find(s); if(it!=M.end())return it->second;
  U c=s&-s,o=0; while(c!=o){o=c;U x=c;while(x){int v=__builtin_ctzll(x);x&=x-1;c|=N[v]&s;}}      // connected component
  double z; if(c!=s) z=Z(c)*Z(s&~c); else {int b=-1,bd=-1;U x=s;while(x){int v=__builtin_ctzll(x);x&=x-1;int d=__builtin_popcountll(N[v]&s);if(d>bd){bd=d;b=v;}} z=Z(s&~(1ULL<<b))+r*Z(s&~(1ULL<<b)&~N[b]);}
  return M[s]=z;}
extern "C" void airtime(int n,const uint8_t*H,double w,double*out){ r=w;M.clear();for(int i=0;i<n;i++){N[i]=0;for(int j=0;j<n;j++)if(H[i*n+j])N[i]|=1ULL<<j;} U a=n==64?~0ULL:(1ULL<<n)-1;double z=Z(a);for(int i=0;i<n;i++)out[i]=r*Z(a&~(1ULL<<i)&~N[i])/z*(1+r)/r;}

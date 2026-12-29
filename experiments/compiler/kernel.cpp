// Specialize a five-site reversible graph census at C++20 translation time.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <chrono>
#include <cstdio>
#include <map>
#include <stdexcept>
#include <utility>
using namespace std;
using U = uint16_t;
constexpr int N=1024, n=5;
constexpr int bit(int a,int b) {
    if(a>b) swap(a,b);
    return 1 << (a*(9-a)/2+b-a-1);
}
consteval auto force() {
    array<U,N> result{};
    for(int x=0;x<N;x++){
        int row[n]={};
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
            if(x&bit(i,j)){row[i]|=1<<j; row[j]|=1<<i;}
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
            if((LAW>>popcount(unsigned(row[i]&row[j])))&1) result[x]|=bit(i,j);
        result[x]^=PIN;
    }
    return result;
}
constexpr auto F=force();
using Perm=array<int,n>;
constexpr auto mapping(Perm p){
    array<U,N> table{};
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
        table[bit(i,j)]=bit(p[i],p[j]);
    for(int x=1;x<N;x++) table[x]=table[x&(x-1)]|table[x&-x];
    return table;
}
// Only admit site swaps that commute with the entire force function.
consteval int discover(){
    int answer=0;
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++){
        Perm p={0,1,2,3,4};
        swap(p[i],p[j]);
        const auto m=mapping(p);
        int x=0;
        while(x<N && F[m[x]]==m[F[x]]) ++x;
        if(x==N) answer|=bit(i,j);
    }
    return answer;
}
constexpr int allowed=discover();
#ifdef INSPECT
int main(){printf("%d\n",allowed);}
#else
#include "plan.hpp"
static_assert((needed & allowed)==needed);
using Hist=map<int,int>;
Hist census(){
    // Only the strategy in plan.hpp is linked. The initial state of each
    // cycle is deliberately unknown until the traversal visits it.
    array<unsigned char,rows*N/8> seen{};
    Hist hist;
    int total=0;
    for(int r=0;r<rows;r++) for(int y=0;y<N;y++){
        int id=r*N+y;
        if(seen[id>>3]&(1<<(id&7))) continue;
        int x=rep(r),a=x,b=y,t=0,mass=0;
        bool repeat=false;
        do {
            if constexpr(needed==0){
                int k=a*N+b;
                seen[k>>3]|=1<<(k&7);
                ++mass;
            }else if(!repeat){
                int j=row(a);
                for(int h=offset(a);h<offset(a+1);h++){
                    int k=j*N+moveSecond(h,b);
                    auto &v=seen[k>>3];
                    if(v&(1<<(k&7))){
                        if(h==offset(a)){repeat=true;break;}
                    }else{
                        v|=1<<(k&7);
                        mass+=weight(j);
                    }
                }
            }
            int next=a^F[b];a=b;b=next;++t;
        }while(a!=x||b!=y);
        if(!mass||mass%t) throw logic_error("orbit mismatch");
        total+=mass;
        hist[t]+=mass/t;
    }
    if(total!=N*N) throw logic_error("incomplete coverage");
    return hist;
}
int main(int argc,char**){
    const auto reference=census();
    for(auto [period,num]:reference) printf("%d %d\n",period,num);
    if(argc>1) for(int trial=0;trial<11;trial++){
        auto start=chrono::steady_clock::now();
        if(census()!=reference) return 1;
        auto elapsed=chrono::steady_clock::now()-start;
        fprintf(stderr,"%lld\n",(long long)chrono::duration_cast<chrono::nanoseconds>(elapsed).count());
    }
}
#endif

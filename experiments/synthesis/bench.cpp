#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <ctime>
#include <cstdio>
#include <cstdint>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
using Word=uint64_t;
using Mask=uint16_t;
#include "generated.hpp"
constexpr int indexOf(int i,int j){
    if(i>j) swap(i,j);
    return i*(9-i)/2+j-i-1;
}
constexpr Mask scalar(Mask b){
    unsigned rows[5]={};
    for(int i=0;i<5;i++) for(int j=i+1;j<5;j++){
        unsigned v=(b>>indexOf(i,j))&1;
        rows[i]|=v<<j; rows[j]|=v<<i;
    }
    Mask f=0;
    for(int i=0;i<5;i++) for(int j=i+1;j<5;j++)
        f|=(popcount(rows[i]&rows[j])==1)<<indexOf(i,j);
    return f;
}
constexpr auto table=[](){
    array<Mask,1024> a{};
    for(int x=0;x<1024;x++) a[x]=scalar(x);
    return a;
}();
template<int i,int j> inline Word handEdge(const Word* x){
    Word terms[3]={}; int p=0;
    for(int k=0;k<5;k++) if(k!=i&&k!=j)
        terms[p++]=x[indexOf(i,k)]&x[indexOf(j,k)];
    const auto [a,b,c]=terms;
    return (a^b^c)&~(a&b&c);
}
inline void hand(const Word* x,Word* y){
    y[0]=handEdge<0,1>(x); y[1]=handEdge<0,2>(x); y[2]=handEdge<0,3>(x);
    y[3]=handEdge<0,4>(x); y[4]=handEdge<1,2>(x); y[5]=handEdge<1,3>(x);
    y[6]=handEdge<1,4>(x); y[7]=handEdge<2,3>(x); y[8]=handEdge<2,4>(x);
    y[9]=handEdge<3,4>(x);
}
struct Block{
    Mask a[64],b[64];
    bool operator==(const Block&)const=default;
};
using Batch=vector<Block>;
inline void pack(const Mask* v, Word* out){
    for(int i=0;i<10;i++){
        Word bits=0;
        for(int k=0;k<64;k++) bits|=Word((v[k]>>i)&1)<<k;
        out[i]=bits;
    }
}
inline void unpack(const Word* v,Mask* out){
    for(int k=0;k<64;k++){
        Mask x=0;
        for(int i=0;i<10;i++) x|=((v[i]>>k)&1)<<i;
        out[k]=x;
    }
}
template<int mode> void run(const Batch& in,Batch& out,int ticks){
    for(size_t j=0;j<in.size();j++){
        if constexpr(mode<2){
            Block z=in[j];
            for(int t=0;t<ticks;t++) for(int k=0;k<64;k++){
                const auto f=mode==0?scalar(z.b[k]):table[z.b[k]];
                Mask c=z.a[k]^f; z.a[k]=z.b[k]; z.b[k]=c;
            }
            out[j]=z;
        }else{
            Word a[10],b[10],f[10];
            pack(in[j].a,a); pack(in[j].b,b);
            for(int t=0;t<ticks;t++){
                if constexpr(mode==2) hand(b,f); else generated(b,f);
                for(int i=0;i<10;i++){Word c=a[i]^f[i];a[i]=b[i];b[i]=c;}
            }
            unpack(a,out[j].a); unpack(b,out[j].b);
        }
    }
}
long long cpu(){
    timespec ts{};
    if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&ts)) throw runtime_error("clock");
    return ts.tv_sec*1000000000LL+ts.tv_nsec;
}
int main(){
    using Fn=void(*)(const Batch&,Batch&,int);
    const Fn methods[]={run<0>,run<1>,run<2>,run<3>};
    Batch all(16384),expected(all.size()),got(all.size());
    for(unsigned x=0;x<(1<<20);x++){
        all[x/64].a[x%64]=x>>10; all[x/64].b[x%64]=x&1023;
    }
    methods[0](all,expected,1);
    for(auto fn:methods){
        fn(all,got,1);
        if(got!=expected) throw runtime_error("pair check failed");
    }
    mt19937 rng(130013);
    Batch in(512),ref(in.size()),out(in.size());
    for(auto& z:in) for(int i=0;i<64;i++){z.a[i]=rng()&1023;z.b[i]=rng()&1023;}
    puts("ticks,round,method,ns,cpu_ns,repeats");
    for(int t:{1,8,64}){
        methods[1](in,ref,t);
        array<int,4> order={0,1,2,3};
        for(int r=-1;r<15;r++){
            shuffle(order.begin(),order.end(),rng);
            for(int m:order){
                const int reps=m==0?1:(m==1?512/t:10);
                const auto before=cpu();
                const auto start=chrono::steady_clock::now();
                for(int rep=0;rep<reps;rep++){
                    methods[m](in,out,t);
                    asm volatile("" ::: "memory");
                }
                auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now()-start).count();
                const auto work=cpu()-before;
                if(out!=ref) throw runtime_error("rollout check failed");
                if(r>=0) printf("%d,%d,%s,%lld,%lld,%d\n",t,r,array{"scalar","lookup","hand","generated"}[m],(long long)ns,work,reps);
            }
        }
    }
}

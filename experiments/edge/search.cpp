#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <cassert>
using U=__uint128_t;
constexpr int M=120, H=220;
constexpr unsigned mask=(1u<<24)-1;
unsigned char allowed[2][1<<24];
unsigned char small[2][16][1<<16];
unsigned char mid[2][8][1<<23];
struct Stat { long long count=0; int best=-1; long long ties=0; U example=0;
 void add(int n,U word) {
    if(n>best){best=n;ties=0;example=word;}
    if(n==best) ++ties;
 }
};
Stat stats[2][M+1],edge[2][M+1];
long long levels[2][M+1];
U actual[M+1];
int phase;
unsigned choices(int n,unsigned history){
    if(n>=24)return allowed[(phase+n)%2][history];
    if(n>=16)return mid[phase][n-16][history];
    return small[phase][n][history];
}
U prefix(U x){
    x^=x<<1;x^=x<<2;x^=x<<4;x^=x<<8;x^=x<<16;x^=x<<32;x^=x<<64;
    return x;
}
void visit(int n,unsigned hist,U prev,U cur,U word,int last,bool fits){
    levels[phase][n]++;
    if(last==n){
        stats[phase][last].count++;
        int width=std::min(n,16);
        fits=(phase==int(actual[n]&1)) && ((word>>(n-width))==((actual[n]>>1)>>(n-width)));
        if(fits) edge[phase][last].count++;
    }
    stats[phase][last].add(n,word);
    if(fits)edge[phase][last].add(n,word);
    unsigned opts=choices(n,hist);
    if(!opts) return;
    if(n==M){
        // Forced white padding. Directly evolve the left row for H updates.
        // Only the nearest H sites matter.
        U near=word, far=0;
        for(int t=0;t<H;t++){
            unsigned l=near&1;
            if(t>=n){
                if(!(choices(t,hist)&(1u<<l)))break;
                hist=(hist*2+l)&mask;
                stats[phase][last].add(t+1,word);
                if(fits)edge[phase][last].add(t+1,word);
            }
            U a=((near>>1)|(far<<127))^(near|(near<<1)|((phase+t)&1));
            far=(far>>1)^(far|(far<<1)|(near>>127));
            near=a;
        }
        return;
    }
    // D_s[j] is site -j at tick s-j. D_(n+1)[1] is the chosen label.
    U delta=prefix(((cur>>1)|prev)<<2);
    for(int b=0;b<=1;b++)if(opts&(1<<b)){
        U d=delta^(b?~U(1):U(0))^U((phase+n+1)&1);
        int bit=(d>>(n+1))&1;
        visit(n+1,(hist*2+b)&mask,cur,d,word|(U(bit)<<n),bit?n+1:last,fits);
    }
}
int main(){
    std::ifstream input("../seed/cones.txt");
    int p,s,f,lines=0;
    while(input>>p>>s>>f){
        ++lines;
        unsigned h=0;
        for(int i=0;i<25;i++){
            int b=(s>>i)&1;
            if(i<16)small[p][i][h]|=1<<b;
            else if(i<24)mid[p][i-16][h]|=1<<b;
            else allowed[p][h]|=1<<b;
            h=h*2+b;
        }
    }
    assert(lines==271);
    U row=1;
    for(int i=0;i<=M;i++){
        for(int j=0;j<=i;j++)actual[i]|=((row>>j)&1)<<(i-j);
        row=(row<<2)^((row<<1)|row);
    }
    for(phase=0;phase<2;phase++){
        visit(0,0,0,phase,0,0,false);
        for(int m=0;m<=M;m++){
            std::cout<<phase<<" "<<m<<" "<<levels[phase][m];
            for(auto st:{stats[phase][m],edge[phase][m]})
                std::cout<<" "<<st.count<<" "<<st.best<<" "<<st.ties<<" "<<(uint64_t)(st.example>>64)<<" "<<(uint64_t)st.example;
            std::cout<<"\n";
        }
    }
}

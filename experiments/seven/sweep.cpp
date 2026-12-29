#include <cstdint>
#include <cassert>
#include <array>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
using namespace std;
using U=uint64_t;
using Bits=array<U,8>;
U prefix(U x){
    x^=x<<1;x^=x<<2;x^=x<<4;x^=x<<8;x^=x<<16;x^=x<<32;
    return x;
}
int phase,goal,best;
int low[512];
vector<array<int,2>> edges;
void visit(int n,int state,const Bits &prev,const Bits &cur,int cost){
    if(cost>=best)return;
    if(cost<low[n])low[n]=cost;
    if(n==goal)return;
    Bits delta{};
    delta[0]=prefix(((cur[0]>>1)|prev[0])<<2);
    for(int i=1;i<8;i++){
        delta[i]=prefix((cur[i]<<1)|(cur[i-1]>>63)|(prev[i]<<2)|(prev[i-1]>>62)) ^ (0-(delta[i-1]>>63));
    }
    int first=(delta[(n+1)/64]>>((n+1)%64))&1;
    for(int bit=0;bit<=1;bit++){
        int b=first^bit;
        int next=edges[state][b]; if(next<0)continue;
        Bits d=delta;
        if(b) for(auto &x:d)x=~x;
        d[0]=(d[0]&~U(1))|U((phase+n+1)&1);
        visit(n+1,next,cur,d,cost+bit);
    }
}
int main(){
    ifstream f("../support/graph.txt");
    int a,b;
    while(f>>a>>b)edges.push_back({a,b});
    assert(edges.size()==29747);

    goal=511;best=73;
    for(int n=0;n<=goal;n++)low[n]=best;
    for(phase=0;phase<2;phase++){
        visit(0,phase,{},Bits{U(phase)},0);
    }
    for(int n=1;n<=goal;n++)cout<<n<<" "<<low[n]<<" "<<(n+6)/7-low[n]<<"\n";
}

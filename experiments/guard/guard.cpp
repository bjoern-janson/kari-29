#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
using U=uint64_t;
using Bits=array<U,11>;
U parity(U x){
    x^=x<<1;x^=x<<2;x^=x<<4;x^=x<<8;x^=x<<16;x^=x<<32;
    return x;
}
int phase,H,ceiling;
uint64_t expanded,closed;
vector<array<int,2>> edges;
int high[704],after[704];
uint64_t depth[704];
void visit(int n,int q,const Bits& prev,const Bits& cur,int d,int low){
    high[n]=max(high[n],d);
    low=min(low,d);
    after[-low]=max(after[-low],d);
    if(d>ceiling){cerr<<"unresolved candidate "<<n<<" "<<d<<endl;exit(1);}
    if(d+H-n<=ceiling){++closed;return;}
    ++expanded;++depth[n];
    Bits delta{};
    delta[0]=parity(((cur[0]>>1)|prev[0])<<2);
    for(int i=1;i<11;i++){
        delta[i]=parity((cur[i]<<1)|(cur[i-1]>>63)|(prev[i]<<2)|(prev[i-1]>>62)) ^ (0-(delta[i-1]>>63));
    }
    for(int b=0;b<=1;b++){
        int next=edges[q][b];if(next<0)continue;
        Bits z=delta;
        if(b) for(auto &x:z)x=~x;
        z[0]=(z[0]&~U(1))|U((phase+n+1)&1);
        int bit=(z[(n+1)/64]>>((n+1)%64))&1;
        visit(n+1,next,cur,z,d+1-7*bit,low);
    }
}
int main(int argc,char** argv){
    assert(argc==3);
    H=stoi(argv[1]);ceiling=stoi(argv[2]);
    assert(H>0&&H<=700&&ceiling>=7);
    ifstream f("../support/graph.txt");
    int a,b;while(f>>a>>b)edges.push_back({a,b});
    assert(edges.size()==29747);
    for(phase=0;phase<2;phase++){
        expanded=closed=0;
        fill_n(high,704,-9999);fill_n(after,704,-9999);fill_n(depth,704,0);
        visit(0,phase,{},Bits{U(phase)},0,0);
        cout<<H<<" "<<ceiling<<" "<<phase<<" "<<expanded<<" "<<closed<<" "<<*max_element(high,high+704)<<" "<<int(max_element(high,high+704)-high);
        for(int cut:{1,7,14,21,28,42,70,105,140,210,280,350,420,490})
            cout<<" "<<*max_element(after+cut,after+704);
        cout<<endl;
    }
}

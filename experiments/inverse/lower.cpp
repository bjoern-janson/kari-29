#include <cassert>
#include <array>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
using namespace std;
using U=__uint128_t;
struct Bits {U a,b;};
U prefix(U x){
    x^=x<<1;x^=x<<2;x^=x<<4;x^=x<<8;x^=x<<16;x^=x<<32;x^=x<<64;
    return x;
}
int phase,goal,best;
long long visits;
string path,word;
vector<array<int,2>> edges;
// Experiment 25 inverse diagonal recurrence, minimizing Hamming weight.
void visit(int n,int state,Bits prev,Bits cur,int cost){
    if(cost>=best)return;
    ++visits;
    if(n==goal){best=cost;word=path;return;}
    U lo=prefix(((cur.a>>1)|prev.a)<<2);
    U hi=prefix((cur.b<<1)|(cur.a>>127)|(prev.b<<2)|(prev.a>>126));
    if(lo>>127)hi=~hi;
    int first=n<127?((lo>>(n+1))&1):((hi>>(n-127))&1);
    for(int bit=0;bit<=1;bit++){
        int b=first^bit;
        int next=edges[state][b]; if(next<0)continue;
        Bits d{lo^(b?~U(1):U(0))^U((phase+n+1)&1),b?~hi:hi};
        path[n]=char('0'+bit);
        visit(n+1,next,cur,d,cost+bit);
    }
}
int main(){
    ifstream f("../support/graph.txt");
    int a,b;
    while(f>>a>>b)edges.push_back({a,b});
    assert(edges.size()==29747);
    int target,i;
    while(cin>>goal>>target>>i){
        assert(goal>=1 && goal<=255);
        for(phase=0;phase<2;phase++){
            visits=0;best=target;path=string(goal,'0');word="-";
            visit(0,phase,{0,0},{U(phase),0},0);
            cout<<goal<<" "<<phase<<" "<<best<<" "<<visits<<" "<<word<<endl;
        }
    }
}

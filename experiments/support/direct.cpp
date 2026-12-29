// Independent exclusion by reconstructing whole temporal columns.
// No diagonal updates, no tracking of the last black bit during search.
#include <cstdint>
#include <cassert>
#include <iostream>
#include <fstream>
#include <array>
#include <vector>
using namespace std;
using U=__uint128_t;
struct Col { U lo,hi; };
vector<array<int,2>> next_state;
long long tested;
int N;
Col center;
void audit(int t, int s, Col left) {
    if(t==N) {
        ++tested;
        Col r=center, c=left;
        for(int j=1;j<=N;j++) {
            if(j>N-27 && N==207 && (c.lo&1))return;
            if(j>120 && N==136 && (c.lo&1))return;
            Col l{((c.lo>>1)|(c.hi<<127))^(c.lo|r.lo),(c.hi>>1)^(c.hi|r.hi)};
            r=c;
            c=l;
        }
        cerr<<"unexpected white padding\n";
        abort();
    }
    for(int bit=0;bit<2;++bit) {
        int d=next_state[s][bit];
        if(d<0)continue;
        Col l=left;
        if(t<128)l.lo|=U(bit)<<t;
        else l.hi|=U(bit)<<(t-128);
        audit(t+1,d,l);
    }
}
int main(){
    ifstream input("graph.txt");
    int a,b;
    while(input>>a>>b)next_state.push_back({a,b});
    assert(next_state.size()==29747);
    for(int n:{136,207}){
        N=n;
        for(int p=0;p<2;p++){
            tested=0;
            U mask=~U(0)/3;
            if(!p)mask<<=1;
            center={mask,mask};
            audit(0,p,{0,0});
            cout<<n<<" "<<p<<" "<<tested<<endl;
        }
    }
}

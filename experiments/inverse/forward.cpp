// Enumerate low-weight left words. Recompute the left neighbor directly
// from the initial row each time we add one more bit.
#include <fstream>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using U=__uint128_t;
vector<array<int,2>> graph;
int phase,goal;
long long visits;
void check(int n,int state,U a,U b,int remaining){
    if(remaining==0)return;
    ++visits;
    assert(n<goal);
    U l=a,h=b;
    for(int t=0;t<n;t++){
        U low=((l>>1)|(h<<127))^(l|(l<<1)|((phase+t)&1));
        h=(h>>1)^(h|(h<<1)|(l>>127));
        l=low;
    }
    // Changing the farthest input flips the answer after exactly n steps.
    for(int bit=0;bit<=1;bit++){
        int next=graph[state][(l&1)^bit];
        if(next<0)continue;
        U aa=a,bb=b;
        if(n<128)aa|=U(bit)<<n;else bb|=U(bit)<<(n-128);
        check(n+1,next,aa,bb,remaining-bit);
    }
}
int main(){
    ifstream f("../support/graph.txt");
    int a,b;
    while(f>>a>>b)graph.push_back({a,b});
    assert(graph.size()==29747);
    int target,i;
    while(cin>>goal>>target>>i){
        assert(goal>0 && goal<=255);
        for(phase=0;phase<2;phase++){
            visits=0;
            check(0,phase,0,0,target);
            cout<<goal<<" "<<phase<<" "<<target<<" "<<visits<<" -\n";
        }
    }
}

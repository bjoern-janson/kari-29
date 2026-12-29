#include <iostream>
#include <cstdint>
#include <utility>
#include <vector>
#include <algorithm>
using namespace std;
using U=uint64_t;
using Pair=pair<U,U>;
int main(){
 int p;U l;
 while(cin>>p>>l){
    Pair start{((U(1)<<p)-1)/3*2,l};
    auto step=[p](Pair v){auto [a,b]=v;return Pair{b,((b>>1)|((b&1)<<(p-1)))^(a|b)};};
    Pair a=start,b=step(start);
    U power=1,period=1,total=1;
    while(a!=b && total<(U(1)<<30)){
        if(period==power){a=b;power*=2;period=0;}
        b=step(b);period++;total++;
    }
    if(a!=b){cout<<p<<" "<<l<<" timeout"<<endl;continue;}
    a=b=start;for(U i=0;i<period;i++)b=step(b);
    U pre=0;
    while(a!=b){a=step(a);b=step(b);pre++;}
    vector<U> counts(p);
    for(U i=0;i<period;i++){
        for(int j=0;j<p;++j)counts[j]+=(a.first>>j)&1;
        a=step(a);
    }
    cout<<p<<" "<<l<<" "<<pre<<" "<<period;
    for(U n:counts)cout<<" "<<n;
    cout<<endl;
 }
}

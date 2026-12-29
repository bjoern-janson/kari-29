#include <array>
#include <random>
#include <algorithm>
#include <iostream>
#include <cstdint>
using namespace std;
using Row=array<uint64_t,52>;
Row tile;
void advanceRow(Row& r,int t,int lo,int hi){
    uint64_t carry=lo?r[lo-1]>>63:t%2;
    for(int i=lo;i<=hi;i++){
        uint64_t x=r[i];
        r[i]=((x<<1)|carry)^(x|(x>>1)|(r[i+1]<<63));
        carry=x>>63;
    }
}
// Heuristic only. Track the leftmost deviation from a periodic background.
// Stop after 100 ticks without a new leftward record.
int probe(Row r){
    int best=800,last=0;
    for(int t=0;t<2450;t++){
        if(t%4==0){
            int i=0;
            while(i<13 && r[i]==tile[i])++i;
            if(i<13) {
                int pos=i*64+__builtin_ctzll(r[i]^tile[i]);
                if(pos<best){best=pos;last=t;}
            }
            if(t-last>100)return last;
        }
        advanceRow(r,t,0,49);
    }
    return last;
}
int main(){
    for(int j=5;j<3200;j+=7)tile[j/64]|=1ULL<<(j%64);
    mt19937_64 g(321);
    array<Row,1024> pool;
    pool.fill(tile);
    int top=0;
    for(int floor=0;floor<=2300;floor+=64){
        array<Row,1024> next;
        int filled=0;
        for(int i=0;i<150000 && filled<1024;i++){
            int j=700+max(0,int(floor/8+int(g()%90)-45));
            Row y=pool[g()%pool.size()];
            y[j/64]^=g()<<(j%64);
            for(int k=j/64+1;k<50;k++)y[k]=g();
            int u=probe(y);
            if(u>=floor)next[filled++]=y;
            if(u>top){
                top=u;
                cout<<floor<<" "<<i<<" "<<top;
                for(auto v:y)cout<<" "<<hex<<v;
                cout<<dec<<endl;
                if(top>=2270)return 0;
            }
        }
        cerr<<floor<<" "<<filled<<endl;
        if(!filled)return 0;
        for(int i=0;i<1024;i++)pool[i]=next[i%filled];
    }
}

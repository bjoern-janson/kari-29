#include <array>
#include <random>
#include <algorithm>
#include <iostream>
#include <cstdint>
#include <vector>
using namespace std;
using U=uint64_t;
using Row=array<U,12>;
Row tile;
struct State { Row row; int cut,t; U hash; };
void probe(State& s){
    Row r=s.row;
    int best=450,last=0;
    U hash=0;
    for(int t=0;t<2350;t++){
        if(t%4==0){
            int i=0;
            while(i<7 && r[i]==tile[i])++i;
            if(i<7) {
                int pos=i*64+__builtin_ctzll(r[i]^tile[i]);
                if(pos<best){best=pos;last=t;hash=hash*1000003+pos+500*t;}
            }
            if(t-last>100)break;
        }
        U carry=t%2;
        for(int i=0;i<12;i++){
            U x=r[i],z=i<11?r[i+1]:0;
            r[i]=((x<<1)|carry)^(x|(x>>1)|(z<<63));
            carry=x>>63;
        }
    }
    s.t=last;s.hash=hash;
}
int main(int argc,char**argv){
    if(argc!=2)return 2;
    for(int j=5;j<768;j+=7)tile[j/64]|=1ULL<<(j%64);
    mt19937_64 g(stoi(argv[1]));
    vector<State> pool={{tile,392,0,0}};
    int top=0;
    for(int round=0;round<104;round++){
        vector<State> all=pool;
        for(int i=0;i<3000;i++){
            State s=pool[g()%pool.size()];
            int j=clamp(s.cut+int(g()%52)-15,392,750);
            s.row[j/64]^=g()<<(j%64);
            for(int k=j/64+1;k<12;k++)s.row[k]=g();
            U old=s.hash;
            probe(s);
            if(s.hash==old)continue;
            s.cut=j;
            all.push_back(s);
            if(s.t>top){
                top=s.t;
                cout<<round<<" "<<j<<" "<<top;
                for(auto v:s.row)cout<<" "<<hex<<v;
                cout<<dec<<endl;
                if(top>=2210)return 0;
            }
        }
        shuffle(all.begin(),all.end(),g);
        stable_sort(all.begin(),all.end(),[](auto&a,auto&b){return a.t>b.t;});
        pool.clear();
        for(auto& s:all){
            int n=0;
            for(auto& p:pool)n+=s.hash==p.hash;
            if(n<3)pool.push_back(s);
            if(pool.size()==80)break;
        }
    }
}

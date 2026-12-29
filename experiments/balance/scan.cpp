#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
#include <array>
using namespace std;
using U=uint64_t;
constexpr int N=4096,W=N/64,S=8192;
struct Row{
 U right[W],left[W],label[W]{};
 int state=0,ones=0;
 U suffix=0;
};
Row rows[S];
struct Hit {int len=-1,n=0,i=0,j=0;};
Hit hits[2][4];
int main(){
 vector<array<int,2>> g;
 ifstream f("../support/graph.txt");
 int a,b;
 while(f>>a>>b)g.push_back({a,b});
 assert(g.size()==29747);
 mt19937_64 rnd(29);
 for(int i=0;i<S;i++){
    auto &v=rows[i];
    int tag; cin>>tag;assert(tag==i);
    for(U& x:v.left)cin>>x;
    U r[W];
    for(int j=0;j<W;j++){U u=rnd();r[j]=v.right[j]=i?u:0;}
    for(int t=0;t<N;t++){
        int c=t&1;
        v.label[t/64]|=U((1-c)^(c|(r[0]&1)))<<(t%64);
        U carry=c;
        for(int j=0;j<(N-t+63)/64;j++){
            U x=r[j];
            r[j]=((x<<1)|carry)^(x|(x>>1)|(j==W-1?0:r[j+1]<<63));
            carry=x>>63;
        }
    }
 }
 assert(cin);
 vector<int> idx(S);
 for(int i=0;i<S;i++)idx[i]=i;
 auto get=[](U *v,int n){return int((v[n/64]>>(n%64))&1);};
 for(int n=0;n<N-1;n++){
    for(auto &v:rows){
        int l=get(v.label,n);
        v.state=g[v.state][l];assert(v.state>=0);
        v.ones+=get(v.left,n);
        v.suffix=(v.suffix>>1)|(U(get(v.left,n))<<63);
    }
    int depth=n+1;
    // At odd depth next signal is forced. Also test a second step
    // when the first is forced by the strip at even depth.
    for(int mode=0;mode<4;mode++){
        auto key=[&](int i){
            auto& v=rows[i];
            return pair<int,int>{mode&1?v.ones:0,mode&2?v.state:0};
        };
        sort(idx.begin(),idx.end(),[&](int i,int j){
            return key(i)!=key(j)?key(i)<key(j):rows[i].suffix<rows[j].suffix;
        });
        int last[3][2]={{-1,-1},{-1,-1},{-1,-1}};
        for(int i:idx){
            auto& v=rows[i];
            if(g[v.state][0]>=0 && g[v.state][1]>=0)continue;
            int bit=get(v.left,depth);
            for(int step=0;step<2;step++){
                if(step && (depth%2 || depth+1>=N))break;
                int next=get(v.left,depth+step);
                int bucket=step?1+bit:0;
                int &prior=last[bucket][next],j=last[bucket][1-next];
                if(j>=0 && key(i)==key(j)){
                    U diff=v.suffix^rows[j].suffix;
                    int len=diff?__builtin_clzll(diff):64;
                    auto& h=hits[step][mode];
                    if(len>h.len)h={len,depth,i,j};
                }
                prior=i;
            }
        }
    }
 }
 for(int k=0;k<2;k++)for(int mode=0;mode<4;mode++){
    auto h=hits[k][mode];
    cout<<k<<" "<<mode<<" "<<h.len<<" "<<h.n<<" "<<h.i<<" "<<h.j<<"\n";
 }
 ofstream file("witnesses.txt");
 for(auto &bucket:hits)for(auto h:bucket)for(int i:{h.i,h.j}){
    file<<i;
    for(U x:rows[i].right)file<<" "<<x;
    file<<"\n";
 }
}

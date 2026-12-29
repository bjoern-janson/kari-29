#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <array>
#include <vector>
#include <string>
using namespace std;
using U=__uint128_t;
constexpr int M=240,H=255;
struct Bits {U a,b;};
U prefix(U x){
    x^=x<<1;x^=x<<2;x^=x<<4;x^=x<<8;x^=x<<16;x^=x<<32;x^=x<<64;
    return x;
}
struct Record {int best=-1; long long ties=0; string word;};
Record stats[2][M+1];
long long levels[2][M+1];
vector<array<int,2>> edges;
int phase,limit;
char path[H+1];
void visit(int n,int state,Bits prev,Bits cur,int last){
    if(n<=limit)levels[phase][n]++;
    Record& r=stats[phase][last];
    if(n>r.best){r.best=n;r.ties=0;r.word=string(path,last);}
    if(n==r.best)r.ties++;
    assert(n<H);
    U lo=prefix((cur.a<<1)|((prev.a<<2)));
    // LSB of cur is the center, excluded from the recurrence.
    if(cur.a&1)lo^=~U(1);
    U hi=prefix((cur.b<<1)|(cur.a>>127)|(prev.b<<2)|(prev.a>>126));
    if(lo>>127)hi=~hi;
    for(int b=0;b<=1;b++){
        int next=edges[state][b]; if(next<0)continue;
        Bits d{lo^(b?~U(1):U(0))^U((phase+n+1)&1),b?~hi:hi};
        int bit=n<127?((d.a>>(n+1))&1):((d.b>>(n-127))&1);
        if(n>=limit && bit)continue;
        path[n]=char('0'+bit);
        visit(n+1,next,cur,d,bit?n+1:last);
    }
}
int main(int argc,char** argv){
    limit=argc>1?stoi(argv[1]):170;
    assert(limit>=0 && limit<=M);
    ifstream input("graph.txt");
    int a,b;
    while(input>>a>>b)edges.push_back({a,b});
    assert(edges.size()>2);
    for(phase=0;phase<2;phase++){
        visit(0,phase,{0,0},{U(phase),0},0);
        for(int m=0;m<=limit;m++){
            auto& r=stats[phase][m];
            cout<<phase<<" "<<m<<" "<<levels[phase][m]<<" "<<r.best<<" "<<r.ties<<" "<<(r.word.empty()?"-":r.word)<<"\n";
        }
    }
}

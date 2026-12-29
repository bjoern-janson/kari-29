#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
using namespace std;
using U=uint64_t;
int main(){
    ifstream f("../seven/periods.txt");
    string line;
    while(getline(f,line)){
        istringstream in(line);
        int p,pre,len;U word;
        if(!(in>>p>>word>>pre>>len)){assert(p>48);continue;}
        U a=((U(1)<<p)-1)/3*2,b=word;
        alignas(64) int64_t d[64]={},peak[64]={},entry[64]={};
        U first=0,second=0;
        for(int i=0;i<pre+len;i++){
            if(i==pre){
                first=a;second=b;
                copy(d,d+p,entry);
            }
            // The nearest left bit is the low bit of b.
            for(int j=0;j<p;j++){
                d[j]+=1-7*int((b>>j)&1);
                peak[j]=max(peak[j],d[j]);
            }
            U next=((b>>1)|((b&1)<<(p-1)))^(a|b);
            a=b;b=next;
        }
        assert(first==a && second==b);
        int64_t best=-INT64_MAX;
        for(int j=0;j<p;j++){
            int blacks;in>>blacks;assert(in);
            assert(d[j]-entry[j]==len-7LL*blacks);
            best=max(best,d[j]-entry[j]);
        }
        cout<<p<<" "<<word<<" "<<pre<<" "<<len<<" "<<best<<" "<<*max_element(peak,peak+p)<<endl;
    }
}

#include <algorithm>
#include <vector>
#include <cstdint>
#include <unordered_map>
#include <cstdio>
#include <cassert>
using namespace std;
struct State {int l,a,b;};
int main(){
    int n;
    while(fread(&n,4,1,stdin)==1){
        vector<State> g(n);
        if(fread(g.data(),sizeof(State),n,stdin)!=size_t(n))return 1;
        unordered_multimap<uint64_t,int> ids;
        vector<vector<int>> states;
        vector<int> mark(n,-1);
        vector<int> result;
        auto intern=[&](vector<int>& v){
            if(v.empty())return -1;
            uint64_t hash=0;
            for(int x:v)hash+=(uint64_t(x+1)*11995408973635179863ULL)^(uint64_t(x+11)*10150724397891781847ULL);
            auto it=ids.equal_range(hash);
            for(auto j=it.first;j!=it.second;++j){
                auto &w=states[j->second];
                if(w.size()==v.size() && all_of(w.begin(),w.end(),[&](int x){return mark[x]==int(result.size());}))return j->second;
            }
            int id=states.size();
            ids.emplace(hash,id);states.push_back(move(v));return id;
        };
        vector<int> init;
        for(int i=0;i<n;++i)init.push_back(i);
        intern(init);
        for(int i=0;i<int(states.size());++i){
            for(int b=0;b<2;++b){
                vector<int> v;
                for(int x:states[i])if(g[x].l==b){
                    for(int y:{g[x].a,g[x].b})if(mark[y]!=int(result.size())){
                        mark[y]=result.size();v.push_back(y);
                    }
                }
                result.push_back(intern(v));
            }
        }
        int m=states.size();
        fwrite(&m,4,1,stdout);fwrite(result.data(),4,2*m,stdout);
    }
}

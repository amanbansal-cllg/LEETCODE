class Solution {
public:
    bool backspaceCompare(string s, string t) {
        stack<char>st;
        stack<char>th;

        for (char ch:s){
            if (ch=='#'){
                if(!st.empty()){
                st.pop();
                }
            }else{
                st.push(ch);
            }
        }

        for (char ch:t){
            if(ch=='#'){
                if(!th.empty()){
                    th.pop();
                }
            }else{
                th.push(ch);
            }
        }
        string ans1;
        while(!st.empty()){
            ans1+=st.top();
            st.pop();
        }
        string ans2;
        while(!th.empty()){
            ans2 += th.top();
            th.pop();
        }
        reverse(ans1.begin(),ans1.end());
        reverse(ans2.begin(),ans2.end());
        return ans1==ans2;

    }
};
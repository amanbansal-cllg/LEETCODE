class Solution {
public:
    vector<int> asteroidCollision(vector<int>& asteroids) {
        stack<int> st;

        for (int as : asteroids ){
            bool des = false;

            while(!st.empty() && st.top()>0 && as<0){
                if (st.top() < -as){
                    st.pop();
                }else if(st.top() == -as){
                    st.pop();
                    des =true;
                    break;
                }else{
                    des = true;
                    // st.pop();
                    break;
                }

            }if (!des){
                st.push(as);
            }
        }
        vector<int>ans;

        while(!st.empty()){
            ans.push_back(st.top());
            st.pop();
        }
        reverse(ans.begin(),ans.end());
        return ans;


    }
};
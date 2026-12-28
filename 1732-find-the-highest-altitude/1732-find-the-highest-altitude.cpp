class Solution {
public:
    int largestAltitude(vector<int>& gain) {
        int n = gain.size();
        int mx = 0;
        int alt = 0;
        for (int i =0;i<n;i++){
            alt += gain[i];
            mx = max(alt,mx);
        }
        return mx;
    }
};
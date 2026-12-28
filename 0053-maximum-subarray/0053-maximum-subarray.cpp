class Solution {
public:
    int maxSubArray(vector<int>& nums) {
        int sum = 0;
        int n = nums.size(),i,m =INT_MIN;
        for (i=0;i<n;i++){
            sum += nums[i];

            if (m<sum) m = sum;
            if (sum<0) sum =0;
        }
        return m;
    }
};
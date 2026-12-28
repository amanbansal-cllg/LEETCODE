class Solution {
public:
    vector<int> smallerNumbersThanCurrent(vector<int>& nums) {
        vector<int>ans;
        int n = nums.size();

        int i = 0;
        int j = 0;
        for(int i =0;i<n;i++){
            int count = 0;
            for(int j =0;j<n;j++){
                if (j!=i && nums[j]<nums[i]){
                    count++;
                }

            }
            ans.push_back(count);
        }
        return ans;

    }
};
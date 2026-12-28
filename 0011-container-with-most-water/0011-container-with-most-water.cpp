class Solution {
public:
    int maxArea(vector<int>& height) {
        int max_area = 0;
        int left = 0;
        int right = height.size()-1;
        int current_area = 0;

        while (left<right){
            current_area = (right-left)*min(height[left],height[right]);
            max_area = max(max_area,current_area);

            if(height[left]<height[right]){
                left++;
            }else{
                right--;
            }

        }return max_area;
    }
};
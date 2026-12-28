class Solution {
public:
    bool canPlaceFlowers(vector<int>& flowerbed, int n) {
        for (int i =0; i<flowerbed.size();i++){
            if (flowerbed[i]==0){
                bool leftempty = (i == 0||flowerbed[i-1]==0);
                bool rightEmpty = (i==flowerbed.size()-1||flowerbed[i+1]==0);

                if (leftempty && rightEmpty){
                    flowerbed[i]=1;
                    n--;
                }
            }
        }return n<=0;
    }
};
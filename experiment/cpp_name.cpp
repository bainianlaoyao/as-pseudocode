#include<bits/stdc++.h>
using  namespace std;
int a = 0;
int foo(int x){
	if(x == 0) return 0;
	else if(x == 1) return 1;
	else{
		int a = 0;
		printf+
		("%d\n",a);
		return foo(x-1) +foo(x-2);
	}
	    
	}


int main(){
    int a=0;
	
    cout<<foo(8)<<endl;
    return 0;
}

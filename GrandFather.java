class GrandFather{
    String name="ram";
    int age = 75;
    void showGrandFather (){
        System.out.println( GrandFather Name+":"+name);
        System.out.println( GrandFather Age+":"+age);
        
    }

}
class Father extends GrandFather{
    String name="shyam";
     void showFather (){
        System.out.println( Father Name+":"+name);
        
    }

}
class Son extends Father{
     void showSon (){
        System.out.println( "Son have a car");
        
    }

}
class inheritance{
    public static void main(String args[]){
        Son s = new Son();
        s.showGrandFather();
        s.showFather();
        s.showSon();
    }
}


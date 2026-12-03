import java.util.*;
public class Enum608 {
  static class E2I<T> implements Iterator<T> {
    Enumeration<T> e;
    E2I(Enumeration<T> e){ this.e = e; }
    public boolean hasNext(){ return e.hasMoreElements(); }
    public T next(){ return e.nextElement(); }
    public void remove(){ throw new UnsupportedOperationException(); }
  }
  static class Bad implements Iterator {
    Enumeration en;
    Bad(Enumeration en){ en = this.en; }
    public boolean hasNext(){ return en.hasMoreElements(); }
    public Object next(){ return en.nextElement(); }
    public void remove(){}
  }
  public static void main(String[] a){
    int[] arr={0,1,2,3};
    Vector v1 = new Vector(Arrays.asList(arr));
    System.out.println("size of Vector(Arrays.asList(int[])): "+v1.size());
    Vector<Integer> v2 = new Vector<Integer>(Arrays.asList(0,1,2,3));
    System.out.println("size of boxed: "+v2.size());
    E2I<Integer> it = new E2I<Integer>(v2.elements());
    StringBuilder sb=new StringBuilder();
    while(it.hasNext()) sb.append(it.next()).append(' ');
    System.out.println(sb);
    try { new Bad(v1.elements()).hasNext(); } catch (NullPointerException ex){ System.out.println("NPE from unassigned field"); }
  }
}

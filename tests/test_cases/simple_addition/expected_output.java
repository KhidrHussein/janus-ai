public class AddNumbers {
    private int wsNum1 = 0;
    private int wsNum2 = 0;
    private int wsResult = 0;

    public void execute() {
        // Implementation of the COBOL logic
        wsResult = wsNum1 + wsNum2;
        System.out.println("RESULT: " + wsResult);
    }
    
    // Getters and setters for test cases
    public void setWsNum1(int value) { this.wsNum1 = value; }
    public void setWsNum2(int value) { this.wsNum2 = value; }
    public int getWsResult() { return wsResult; }
    
    public static void main(String[] args) {
        AddNumbers program = new AddNumbers();
        // For testing, we'll set values directly rather than using Scanner
        // In a real test, these would be set by the test runner
        if (args.length >= 2) {
            program.setWsNum1(Integer.parseInt(args[0]));
            program.setWsNum2(Integer.parseInt(args[1]));
        }
        program.execute();
    }
}

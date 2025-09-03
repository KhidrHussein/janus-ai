import com.google.gson.Gson;
import java.util.HashMap;
import java.util.Map;

public class AddNumbers {
    private int wsNum1 = 0;
    private int wsNum2 = 0;
    private int wsResult = 0;
    private static final Gson gson = new Gson();

    public void execute() {
        // Implementation of the COBOL logic
        wsResult = wsNum1 + wsNum2;
        
        // Create result map
        Map<String, Object> result = new HashMap<>();
        result.put("wsResult", wsResult);
        
        // Output as JSON for easier parsing
        System.out.println(gson.toJson(result));
    }
    
    // Getters and setters for test cases
    public void setWsNum1(int value) { this.wsNum1 = value; }
    public void setWsNum2(int value) { this.wsNum2 = value; }
    public int getWsResult() { return wsResult; }
    
    public static void main(String[] args) {
        AddNumbers program = new AddNumbers();
        
        // Parse command line arguments
        if (args.length >= 2) {
            try {
                program.setWsNum1(Integer.parseInt(args[0]));
                program.setWsNum2(Integer.parseInt(args[1]));
            } catch (NumberFormatException e) {
                Map<String, String> error = new HashMap<>();
                error.put("error", "Invalid input: " + e.getMessage());
                System.out.println(gson.toJson(error));
                System.exit(1);
            }
        } else if (args.length == 1) {
            // Try to parse as JSON input
            try {
                Map<?, ?> input = gson.fromJson(args[0], Map.class);
                if (input.containsKey("wsNum1")) program.setWsNum1(((Number)input.get("wsNum1")).intValue());
                if (input.containsKey("wsNum2")) program.setWsNum2(((Number)input.get("wsNum2")).intValue());
            } catch (Exception e) {
                Map<String, String> error = new HashMap<>();
                error.put("error", "Invalid JSON input: " + e.getMessage());
                System.out.println(gson.toJson(error));
                System.exit(1);
            }
        }
        
        program.execute();
    }
}

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class Main {
    private static String quote(String text) {
        StringBuilder out = new StringBuilder("\"");
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '"' || c == '\\') out.append('\\').append(c);
            else if (c < 32) out.append(String.format("\\u%04x", (int) c));
            else out.append(c);
        }
        return out.append('"').toString();
    }

    public static void main(String[] args) throws Exception {
        String resultPath = System.getenv("RESULT_PATH");
        Scanner input = new Scanner(System.in, StandardCharsets.UTF_8);
        Solution solution = new Solution();
        Object answer;
        // Reflection keeps this adapter compilable with each single-method Solution.
        if (args[0].equals("group-anagrams")) {
            int n = input.nextInt();
            input.nextLine();
            String[] words = new String[n];
            for (int i = 0; i < n; i++) words[i] = input.nextLine();
            answer = Solution.class.getMethod("groupAnagrams", String[].class)
                    .invoke(solution, (Object) words);
            StringBuilder json = new StringBuilder("[");
            boolean firstGroup = true;
            for (Object group : (List<?>) answer) {
                if (!firstGroup) json.append(',');
                firstGroup = false;
                json.append('[');
                boolean firstWord = true;
                for (Object word : (List<?>) group) {
                    if (!firstWord) json.append(',');
                    firstWord = false;
                    json.append(quote((String) word));
                }
                json.append(']');
            }
            answer = json.append(']').toString();
        } else if (args[0].equals("binary-tree-maximum-path-sum")) {
            int n = input.nextInt();
            String[] values = new String[n];
            for (int i = 0; i < n; i++) values[i] = input.next();
            TreeNode root = new TreeNode(Integer.parseInt(values[0]));
            ArrayDeque<TreeNode> queue = new ArrayDeque<>();
            queue.add(root);
            int pos = 1;
            while (!queue.isEmpty() && pos < n) {
                TreeNode parent = queue.remove();
                if (!values[pos].equals("null")) {
                    parent.left = new TreeNode(Integer.parseInt(values[pos]));
                    queue.add(parent.left);
                }
                pos++;
                if (pos < n) {
                    if (!values[pos].equals("null")) {
                        parent.right = new TreeNode(Integer.parseInt(values[pos]));
                        queue.add(parent.right);
                    }
                    pos++;
                }
            }
            answer = Solution.class.getMethod("maxPathSum", TreeNode.class)
                    .invoke(solution, root);
        } else {
            int n = input.nextInt(), m = input.nextInt();
            int[] a = new int[n], b = new int[m];
            for (int i = 0; i < n; i++) a[i] = input.nextInt();
            for (int i = 0; i < m; i++) b[i] = input.nextInt();
            answer = Solution.class.getMethod("findMedianSortedArrays", int[].class, int[].class)
                    .invoke(solution, a, b);
        }
        try (PrintWriter out = new PrintWriter(resultPath, StandardCharsets.UTF_8)) {
            out.print(answer);
        }
    }
}

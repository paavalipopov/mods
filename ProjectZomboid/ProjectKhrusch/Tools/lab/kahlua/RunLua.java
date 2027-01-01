import se.krka.kahlua.j2se.J2SEPlatform;
import se.krka.kahlua.luaj.compiler.LuaCompiler;
import se.krka.kahlua.vm.KahluaTable;
import se.krka.kahlua.vm.KahluaThread;
import se.krka.kahlua.vm.LuaClosure;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Runs Lua files one after the other in Kahlua, the game's own Lua, without the game. It prints what the last one returns.
 * For scripts that only calculate, such as ProjectKhrusch_Plan.lua: numbers in Kahlua may differ from those in Lua 5.1.
 *
 * It needs Java 25, like the game, and the game's projectzomboid.jar. From this folder:
 *
 *   javac -cp projectzomboid.jar -d /tmp/kahlua RunLua.java
 *   java -cp projectzomboid.jar:/tmp/kahlua RunLua LAYOUT.lua PLAN.lua test_chance.lua
 *
 * Kahlua reads stdlib.lua from the folder where it is started. The one here has just enough for our scripts.
 */
public class RunLua {
    public static void main(String[] files) throws Exception {
        J2SEPlatform platform = new J2SEPlatform();
        KahluaTable env = platform.newEnvironment();
        KahluaThread thread = new KahluaThread(platform, env);
        thread.debugOwnerThread = Thread.currentThread();
        Object last = null;
        for (String file : files) {
            String name = Path.of(file).getFileName().toString();
            LuaClosure code = LuaCompiler.loadstring(Files.readString(Path.of(file)), name, env);
            Object[] result = thread.pcall(code, new Object[0]);
            if (result[0] != Boolean.TRUE) {
                System.out.println(name + " failed: " + (result.length > 1 ? result[1] : ""));
                System.exit(1);
            }
            last = result.length > 1 ? result[1] : null;
        }
        System.out.println(last);
    }
}

import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const outputPath = process.env.MODEL_OUTPUT_PATH
  ? path.resolve(process.env.MODEL_OUTPUT_PATH)
  : path.resolve(__dirname, "../data/sample-output.json");

export const setupWatcher = (io) => {
  console.log("[INFO] Watching ML model output file:", outputPath);

  fs.watchFile(outputPath, { interval: 1000 }, () => {
    try {
      const raw = fs.readFileSync(outputPath, "utf8");
      const data = JSON.parse(raw);

      const envStatus = data.environment_status ?? data.env_status_model?.status;
      const survivalTime =
        data.survival_time ?? data.survival_timer_model?.estimated_survival_time_sec;

      io.emit("env_update", { environment_status: envStatus });
      console.log("[SOCKET] Emitted environment status:", envStatus);

      if (envStatus === "danger" && survivalTime != null) {
        io.emit("survival_time", { survival_time: survivalTime });
        console.log("[SOCKET] Emitted survival time:", survivalTime);

        setTimeout(() => {
          io.emit("survival_end", { message: "Survival time ended" });
          console.log("[SOCKET] Survival time ended — emission stopped.");
        }, survivalTime * 1000);
      }
    } catch (err) {
      console.error("[ERROR] Error reading model output:", err.message);
    }
  });
};

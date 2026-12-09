import { readPredictions } from "../utils/predictions.js";

export const getSurvivalTime = (req, res) => {
  try {
    res.status(200).json({
      success: true,
      message: "Survival time monitoring started and emitting every 2 seconds",
    });

    const interval = setInterval(() => {
      try {
        const data = readPredictions();
        const envStatus = data.env_status?.[0] || "Unknown";
        const survivalTime = data.survival_prediction?.[0]?.[0] ?? null;

        req.io.emit("survival_update", {
          environment_status: envStatus,
          survival_time_seconds: survivalTime,
        });
      } catch (err) {
        console.error("[ERROR] Failed to read predictions.json:", err);
      }
    }, 2000);

    req.on("close", () => clearInterval(interval));
  } catch (err) {
    console.error("[ERROR] Survival watcher setup failed:", err);
    res
      .status(500)
      .json({ success: false, message: "Error reading ML output setup" });
  }
};

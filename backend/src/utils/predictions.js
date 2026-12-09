import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const DEFAULT_PREDICTIONS_PATH = path.resolve(__dirname, "../data/predictions.json");

export const getPredictionsPath = () =>
  process.env.PREDICTIONS_PATH
    ? path.resolve(process.env.PREDICTIONS_PATH)
    : DEFAULT_PREDICTIONS_PATH;

export const readPredictions = () => {
  const raw = fs.readFileSync(getPredictionsPath(), "utf-8");
  return JSON.parse(raw);
};

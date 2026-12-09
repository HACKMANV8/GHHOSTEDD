import mongoose from "mongoose";

const connectToMongoDB = async () => {
  const uri = process.env.MONGO_URI;
  if (!uri) {
    console.warn("[WARN] MONGO_URI not set — skipping MongoDB connection in dev.");
    return;
  }

  try {
    await mongoose.connect(uri);
    console.log("[OK] MongoDB connected");
  } catch (err) {
    console.error("[ERROR] MongoDB connection error:", err);
  }
};

export default connectToMongoDB;

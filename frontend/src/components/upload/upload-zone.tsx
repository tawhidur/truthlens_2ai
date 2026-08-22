"use client";

import { useCallback, useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  Upload,
  Image as ImageIcon,
  Music,
  Video,
  X,
  Loader2,
  AlertCircle,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { uploadMedia, pollUntilComplete } from "@/lib/api";
import { formatFileSize } from "@/lib/utils";
import {
  ACCEPTED_FILE_TYPES,
  ACCEPTED_MIME_TYPES,
  type MediaType,
} from "@/types/analysis";

function detectMediaType(file: File): MediaType | null {
  if (file.type.startsWith("image/")) return "image";
  if (file.type.startsWith("audio/")) return "audio";
  if (file.type.startsWith("video/")) return "video";

  const ext = `.${file.name.split(".").pop()?.toLowerCase()}`;
  for (const [type, extensions] of Object.entries(ACCEPTED_FILE_TYPES)) {
    if (extensions.includes(ext)) return type as MediaType;
  }
  return null;
}

const mediaIcons = {
  image: ImageIcon,
  audio: Music,
  video: Video,
};

const statusLabels: Record<string, string> = {
  queued: "Queued for analysis...",
  processing: "Running forensic pipeline...",
  completed: "Analysis complete",
};

export function UploadZone() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [mediaType, setMediaType] = useState<MediaType | null>(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusText, setStatusText] = useState("");
  const [error, setError] = useState<string | null>(null);

  const handleFile = useCallback(
    (selected: File) => {
      setError(null);
      const type = detectMediaType(selected);

      if (!type) {
        setError(
          "Unsupported file type. Please upload an image, audio, or video file."
        );
        return;
      }

      if (selected.size > 100 * 1024 * 1024) {
        setError("File size must be under 100 MB.");
        return;
      }

      setFile(selected);
      setMediaType(type);

      if (preview) URL.revokeObjectURL(preview);

      if (type === "image" || type === "video") {
        setPreview(URL.createObjectURL(selected));
      } else {
        setPreview(null);
      }
    },
    [preview]
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const dropped = e.dataTransfer.files[0];
      if (dropped) handleFile(dropped);
    },
    [handleFile]
  );

  const clearFile = () => {
    setFile(null);
    setMediaType(null);
    if (preview) URL.revokeObjectURL(preview);
    setPreview(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!file) return;

    setUploading(true);
    setProgress(10);
    setStatusText("Uploading file...");
    setError(null);

    try {
      const result = await uploadMedia(file);
      setProgress(40);
      setStatusText(statusLabels[result.status] ?? "Analyzing...");

      await pollUntilComplete(result.analysisId, (status) => {
        setStatusText(statusLabels[status.status] ?? status.status);
        if (status.status === "queued") setProgress(50);
        if (status.status === "processing") setProgress(75);
        if (status.status === "completed") setProgress(100);
      });

      router.push(`/report/${result.analysisId}`);
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Upload failed";
      if (message.includes("fetch") || message.includes("Failed to fetch")) {
        setError(
          "Backend unavailable. Start it with: cd backend && source venv/bin/activate && uvicorn app.main:app --reload --port 8000"
        );
      } else {
        setError(message);
      }
    } finally {
      setUploading(false);
    }
  };

  const Icon = mediaType ? mediaIcons[mediaType] : Upload;
  const acceptedExtensions = Object.values(ACCEPTED_FILE_TYPES)
    .flat()
    .join(",");

  return (
    <div className="mx-auto max-w-2xl">
      <AnimatePresence mode="wait">
        {!file ? (
          <motion.div
            key="dropzone"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
          >
            <Card
              glass
              className={`cursor-pointer transition-all ${
                dragging
                  ? "border-primary ring-2 ring-primary/20"
                  : "hover:border-primary/30"
              }`}
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={onDrop}
              onClick={() => document.getElementById("file-input")?.click()}
            >
              <CardContent className="flex flex-col items-center px-6 py-16 text-center">
                <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10 text-primary">
                  <Upload className="h-8 w-8" aria-hidden="true" />
                </div>
                <h3 className="mt-6 text-lg font-semibold">
                  Drop your file here
                </h3>
                <p className="mt-2 max-w-sm text-sm text-muted">
                  Images (JPG, PNG, WEBP, HEIC), Audio (MP3, WAV, AAC, FLAC),
                  or Video (MP4, MOV, AVI, MKV)
                </p>
                <Button variant="secondary" className="mt-6" type="button">
                  Browse Files
                </Button>
                <input
                  id="file-input"
                  type="file"
                  className="sr-only"
                  accept={[...ACCEPTED_MIME_TYPES, acceptedExtensions].join(
                    ","
                  )}
                  onChange={(e) => {
                    const selected = e.target.files?.[0];
                    if (selected) handleFile(selected);
                  }}
                />
              </CardContent>
            </Card>
          </motion.div>
        ) : (
          <motion.div
            key="preview"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
          >
            <Card glass>
              <CardContent className="p-6">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-center gap-4">
                    {preview && mediaType === "image" ? (
                      // eslint-disable-next-line @next/next/no-img-element
                      <img
                        src={preview}
                        alt="Preview"
                        className="h-20 w-20 rounded-xl object-cover"
                      />
                    ) : preview && mediaType === "video" ? (
                      <video
                        src={preview}
                        className="h-20 w-20 rounded-xl object-cover"
                        muted
                      />
                    ) : (
                      <div className="flex h-20 w-20 items-center justify-center rounded-xl bg-muted-bg">
                        <Icon
                          className="h-8 w-8 text-primary"
                          aria-hidden="true"
                        />
                      </div>
                    )}
                    <div>
                      <p className="font-medium">{file.name}</p>
                      <p className="text-sm text-muted">
                        {formatFileSize(file.size)} · {mediaType}
                      </p>
                    </div>
                  </div>
                  {!uploading && (
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={clearFile}
                      aria-label="Remove file"
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  )}
                </div>

                {uploading && (
                  <div className="mt-6 space-y-2">
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted">{statusText}</span>
                      <span className="font-medium">{progress}%</span>
                    </div>
                    <Progress value={progress} />
                  </div>
                )}

                {!uploading && (
                  <Button className="mt-6 w-full" onClick={handleAnalyze}>
                    Start Analysis
                  </Button>
                )}
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>

      {error && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="mt-4 flex items-start gap-2 rounded-xl border border-danger/20 bg-danger/5 px-4 py-3 text-sm text-danger"
          role="alert"
        >
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>{error}</span>
        </motion.div>
      )}

      {uploading && (
        <div className="mt-8 flex items-center justify-center gap-2 text-sm text-muted">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          {statusText}
        </div>
      )}
    </div>
  );
}

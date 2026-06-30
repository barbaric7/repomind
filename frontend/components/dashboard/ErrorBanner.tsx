import { AlertCircle } from "lucide-react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

interface ErrorBannerProps {
  message: string;
}

export function ErrorBanner({ message }: ErrorBannerProps) {
  return (
    <Alert
      variant="destructive"
      className="mt-4 border-red-900/50 bg-red-950/30 text-red-300"
    >
      <AlertCircle className="h-4 w-4" />
      <AlertTitle>Analysis failed</AlertTitle>
      <AlertDescription>{message}</AlertDescription>
    </Alert>
  );
}

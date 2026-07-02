import { RepoWorkspace } from "@/components/workspace/RepoWorkspace";

interface RepoPageProps {
  params: Promise<{ repoName: string }>;
}

export default async function RepoPage({ params }: RepoPageProps) {
  const { repoName } = await params;

  return <RepoWorkspace repoName={decodeURIComponent(repoName)} />;
}

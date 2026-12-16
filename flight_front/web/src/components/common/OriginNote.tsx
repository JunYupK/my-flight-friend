// 김포 출발 Trip에만 붙는 작은 표시. 인천 출발(기본)은 아무것도 그리지 않는다.
export default function OriginNote({ origin }: { origin: string }) {
  if (origin !== "GMP") return null;
  return <span className="text-xs font-normal text-muted-foreground">김포 출발</span>;
}

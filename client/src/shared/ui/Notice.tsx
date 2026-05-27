type NoticeProps = {
  tone?: "info" | "error" | "success";
  children: string;
};

export function Notice({ children, tone = "info" }: NoticeProps) {
  return <div className={`notice notice-${tone}`}>{children}</div>;
}

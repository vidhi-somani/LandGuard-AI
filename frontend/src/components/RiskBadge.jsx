// Risk is shown with a text label AND a distinct shape, never colour alone.
const SHAPE = { High: "▲", Medium: "◆", Low: "●" };
export default function RiskBadge({ risk, probability }) {
  if (!risk) return <span className="badge none">Not assessed</span>;
  return (
    <span className={`badge ${risk.toLowerCase()}`}>
      <span aria-hidden="true">{SHAPE[risk]}</span> {risk}
      {probability != null && <b>{Math.round(probability * 100)}%</b>}
    </span>
  );
}

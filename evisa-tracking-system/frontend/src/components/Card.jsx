export default function Card({ children, className = "", hover = false }) {
  return (
    <div className={`${hover ? "card" : "card-flat"} ${className}`}>{children}</div>
  );
}

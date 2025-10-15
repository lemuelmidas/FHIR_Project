import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

export default function ChartComponent({ entries }) {
  // Count patients per condition
  const dataMap = {};
  entries.forEach((p) => {
    dataMap[p.condition] = (dataMap[p.condition] || 0) + 1;
  });
  const data = Object.keys(dataMap).map((key) => ({ condition: key, count: dataMap[key] }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <XAxis dataKey="condition" />
        <YAxis />
        <Tooltip />
        <Bar dataKey="count" fill="#0070f3" />
      </BarChart>
    </ResponsiveContainer>
  );
}

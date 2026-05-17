import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div className="flex items-center justify-center h-64">
      <div className="text-center">
        <p className="text-6xl font-bold text-gray-200 mb-4">404</p>
        <p className="text-lg text-gray-500 mb-6">页面未找到</p>
        <Link to="/" className="text-sm text-indigo-600 hover:text-indigo-800">
          返回首页 →
        </Link>
      </div>
    </div>
  );
}

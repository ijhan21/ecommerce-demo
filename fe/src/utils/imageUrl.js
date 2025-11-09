/**
 * 이미지 URL을 절대 경로로 변환
 * @param {string} imageUrl - API에서 받은 이미지 URL
 * @returns {string} - 절대 URL
 */
export const getImageUrl = (imageUrl) => {
  if (!imageUrl) return null;

  // 이미 절대 URL인 경우 (http:// 또는 https://로 시작)
  if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
    return imageUrl;
  }

  // 상대 경로인 경우 백엔드 URL을 앞에 붙임
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';
  const backendUrl = apiBaseUrl.replace('/api', ''); // /api 제거

  // URL 시작 부분의 슬래시 처리
  const normalizedImageUrl = imageUrl.startsWith('/') ? imageUrl : `/${imageUrl}`;

  return `${backendUrl}${normalizedImageUrl}`;
};

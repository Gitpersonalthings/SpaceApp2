const API_URL = 'http://localhost:8000';

export const asteroidAPI = {
  calculate: async (diameter: number, velocity: number, latitude: number = 0, longitude: number = 0) => {
    try {
      const response = await fetch(
        `${API_URL}/calculate?diameter=${diameter}&velocity=${velocity}&latitude=${latitude}&longitude=${longitude}`,
        { method: 'POST' }
      );
      return await response.json();
    } catch (error) {
      console.error('Error:', error);
      return null;
    }
  }
};

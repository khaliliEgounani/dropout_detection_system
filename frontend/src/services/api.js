// Configuration des URLs des services
// Utilisation de la gateway pour éviter les problèmes de CORS
const API_BASE_URL = 'http://localhost:8000';
const AUTH_SERVICE_URL = `${API_BASE_URL}/auth`;
const DATA_SERVICE_URL = `${API_BASE_URL}/data`;
const MODEL_SERVICE_URL = `${API_BASE_URL}/model`;
const PREPROCESS_SERVICE_URL = `${API_BASE_URL}/preprocess`;

// Exposer les URLs pour utilisation dans les composants
export { AUTH_SERVICE_URL, DATA_SERVICE_URL, MODEL_SERVICE_URL, PREPROCESS_SERVICE_URL };

// Classe pour gérer les appels API
class ApiService {
    constructor() {
        this.token = localStorage.getItem('token');
        this.user = JSON.parse(localStorage.getItem('user') || 'null');
    }

    // Méthodes utilitaires
    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }

    setUser(user) {
        this.user = user;
        localStorage.setItem('user', JSON.stringify(user));
    }

    clearAuth() {
        this.token = null;
        this.user = null;
        localStorage.removeItem('token');
        localStorage.removeItem('user');
    }

    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
        };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        return headers;
    }

    async request(url, options = {}) {
        try {
            console.log('API Request:', { url, method: options.method || 'GET', headers: this.getHeaders() });
            
            const response = await fetch(url, {
                ...options,
                headers: this.getHeaders(),
            });

            console.log('API Response:', { status: response.status, statusText: response.statusText });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                console.error('API Error Response:', errorData);
                throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            console.log('API Success Response:', data);
            return data;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    // Authentification
    async login(username, password) {
        const response = await this.request(`${AUTH_SERVICE_URL}/api/auth/login`, {
            method: 'POST',
            body: JSON.stringify({ username, password }),
        });
        
        this.setToken(response.access_token);
        this.setUser(response.user);
        return response;
    }

    async register(userData) {
        const response = await this.request(`${AUTH_SERVICE_URL}/api/auth/register`, {
            method: 'POST',
            body: JSON.stringify(userData),
        });
        return response;
    }

    async logout() {
        try {
            await this.request(`${AUTH_SERVICE_URL}/api/auth/logout`, {
                method: 'POST',
            });
        } catch (error) {
            console.warn('Logout request failed:', error);
        } finally {
            this.clearAuth();
        }
    }

    async getCurrentUser() {
        if (!this.token) return null;
        
        try {
            const user = await this.request(`${AUTH_SERVICE_URL}/api/auth/me`);
            this.setUser(user);
            return user;
        } catch (error) {
            this.clearAuth();
            return null;
        }
    }

    // Gestion des élèves
    async getStudents(filters = {}) {
        const queryParams = new URLSearchParams();
        Object.entries(filters).forEach(([key, value]) => {
            if (value !== undefined && value !== null) {
                queryParams.append(key, value);
            }
        });

        const url = `${DATA_SERVICE_URL}/students/?${queryParams.toString()}`;
        return await this.request(url);
    }

    async getStudent(id) {
        return await this.request(`${DATA_SERVICE_URL}/students/${id}`);
    }

    async createStudent(studentData) {
        return await this.request(`${DATA_SERVICE_URL}/students/`, {
            method: 'POST',
            body: JSON.stringify(studentData),
        });
    }

    async updateStudent(id, studentData) {
        return await this.request(`${DATA_SERVICE_URL}/students/${id}`, {
            method: 'PUT',
            body: JSON.stringify(studentData),
        });
    }

    async deleteStudent(id) {
        return await this.request(`${DATA_SERVICE_URL}/students/${id}`, {
            method: 'DELETE',
        });
    }

    // Prédictions IA
    async predictDropout(studentData) {
        return await this.request(`${MODEL_SERVICE_URL}/predict`, {
            method: 'POST',
            body: JSON.stringify({
                students: [studentData],
                model_type: 'random_forest'
            }),
        });
    }

    async predictBatchDropout(studentsData) {
        return await this.request(`${MODEL_SERVICE_URL}/predict`, {
            method: 'POST',
            body: JSON.stringify({
                students: studentsData,
                model_type: 'random_forest'
            }),
        });
    }

    async getModelInfo() {
        return await this.request(`${MODEL_SERVICE_URL}/models`);
    }

    async getModelPerformance(modelType) {
        return await this.request(`${MODEL_SERVICE_URL}/model/${modelType}/performance`);
    }

    // Statistiques
    async getDashboardStats() {
        const students = await this.getStudents();
        
        // Calculer les statistiques
        const totalStudents = students.length;
        const highRiskStudents = students.filter(s => s.dropout_risk >= 0.7).length;
        const mediumRiskStudents = students.filter(s => s.dropout_risk >= 0.4 && s.dropout_risk < 0.7).length;
        const lowRiskStudents = students.filter(s => s.dropout_risk < 0.4).length;
        
        const dropoutRate = totalStudents > 0 ? (highRiskStudents / totalStudents * 100).toFixed(1) : 0;
        
        // Répartition par niveau
        const levelDistribution = students.reduce((acc, student) => {
            const level = student.grade_level || 'Non spécifié';
            acc[level] = (acc[level] || 0) + 1;
            return acc;
        }, {});

        return {
            totalStudents,
            highRiskStudents,
            mediumRiskStudents,
            lowRiskStudents,
            dropoutRate: `${dropoutRate}%`,
            levelDistribution,
            recentStudents: students.slice(-10) // 10 derniers élèves
        };
    }

    // Alertes
    async getAlerts() {
        const students = await this.getStudents();
        const highRiskStudents = students
            .filter(s => s.dropout_risk >= 0.7)
            .sort((a, b) => b.dropout_risk - a.dropout_risk)
            .slice(0, 5);

        return highRiskStudents.map(student => ({
            id: student.id,
            type: 'high_risk',
            title: `Élève à risque élevé`,
            message: `${student.name} présente un risque d'abandon de ${(student.dropout_risk * 100).toFixed(1)}%`,
            student: student,
            timestamp: new Date().toISOString()
        }));
    }
}

    // Instance singleton
const apiService = new ApiService();

// Ajouter les URLs à l'instance pour l'export
apiService.AUTH_SERVICE_URL = AUTH_SERVICE_URL;
apiService.DATA_SERVICE_URL = DATA_SERVICE_URL;
apiService.MODEL_SERVICE_URL = MODEL_SERVICE_URL;
apiService.PREPROCESS_SERVICE_URL = PREPROCESS_SERVICE_URL;

export default apiService;

import React, { useState, useEffect } from 'react';
import apiService from '../services/api';

const StudentsManagement = () => {
    const [students, setStudents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [showForm, setShowForm] = useState(false);
    const [editingStudent, setEditingStudent] = useState(null);
    const [filters, setFilters] = useState({
        grade_level: '',
        risk_level: '',
        search: ''
    });

    // Formulaire d'élève
    const [formData, setFormData] = useState({
        name: '',
        age: '',
        gender: '',
        grade_level: '',
        attendance_rate: '',
        gpa: '',
        absences: '',
        parent_education: '',
        socioeconomic_status: '',
        extracurricular_activities: '',
        study_hours_per_week: '',
        previous_failures: '',
        family_support: '',
        internet_access: '',
        transportation: '',
        health_issues: '',
        behavioral_issues: '',
        academic_goals: ''
    });

    useEffect(() => {
        loadStudents();
    }, []);

    const loadStudents = async () => {
        try {
            setLoading(true);
            const data = await apiService.getStudents();
            setStudents(data);
        } catch (error) {
            setError('Erreur lors du chargement des élèves');
            console.error('Load students error:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleFilterChange = (e) => {
        const { name, value } = e.target;
        setFilters(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const filteredStudents = students.filter(student => {
        const matchesSearch = student.name?.toLowerCase().includes(filters.search.toLowerCase()) ||
                            student.grade_level?.toLowerCase().includes(filters.search.toLowerCase());
        const matchesGrade = !filters.grade_level || student.grade_level === filters.grade_level;
        const matchesRisk = !filters.risk_level || getRiskLevel(student.dropout_risk) === filters.risk_level;
        
        return matchesSearch && matchesGrade && matchesRisk;
    });

    const getRiskLevel = (risk) => {
        if (risk >= 0.7) return 'Élevé';
        if (risk >= 0.4) return 'Moyen';
        return 'Faible';
    };

    const getRiskColor = (risk) => {
        if (risk >= 0.7) return 'text-red-600 bg-red-100';
        if (risk >= 0.4) return 'text-yellow-600 bg-yellow-100';
        return 'text-green-600 bg-green-100';
    };

    const handleFormChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: value
        }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            setLoading(true);
            
            // Convertir les valeurs numériques
            const studentData = {
                ...formData,
                age: parseInt(formData.age) || 0,
                attendance_rate: parseFloat(formData.attendance_rate) || 0,
                gpa: parseFloat(formData.gpa) || 0,
                absences: parseInt(formData.absences) || 0,
                extracurricular_activities: parseInt(formData.extracurricular_activities) || 0,
                study_hours_per_week: parseFloat(formData.study_hours_per_week) || 0,
                previous_failures: parseInt(formData.previous_failures) || 0
            };

            if (editingStudent) {
                await apiService.updateStudent(editingStudent.id, studentData);
            } else {
                await apiService.createStudent(studentData);
            }

            setShowForm(false);
            setEditingStudent(null);
            resetForm();
            loadStudents();
        } catch (error) {
            setError('Erreur lors de la sauvegarde de l\'élève');
            console.error('Save student error:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleEdit = (student) => {
        setEditingStudent(student);
        setFormData({
            name: student.name || '',
            age: student.age?.toString() || '',
            gender: student.gender || '',
            grade_level: student.grade_level || '',
            attendance_rate: student.attendance_rate?.toString() || '',
            gpa: student.gpa?.toString() || '',
            absences: student.absences?.toString() || '',
            parent_education: student.parent_education || '',
            socioeconomic_status: student.socioeconomic_status || '',
            extracurricular_activities: student.extracurricular_activities?.toString() || '',
            study_hours_per_week: student.study_hours_per_week?.toString() || '',
            previous_failures: student.previous_failures?.toString() || '',
            family_support: student.family_support || '',
            internet_access: student.internet_access || '',
            transportation: student.transportation || '',
            health_issues: student.health_issues || '',
            behavioral_issues: student.behavioral_issues || '',
            academic_goals: student.academic_goals || ''
        });
        setShowForm(true);
    };

    const handleDelete = async (studentId) => {
        if (window.confirm('Êtes-vous sûr de vouloir supprimer cet élève ?')) {
            try {
                await apiService.deleteStudent(studentId);
                loadStudents();
            } catch (error) {
                setError('Erreur lors de la suppression de l\'élève');
                console.error('Delete student error:', error);
            }
        }
    };

    const resetForm = () => {
        setFormData({
            name: '',
            age: '',
            gender: '',
            grade_level: '',
            attendance_rate: '',
            gpa: '',
            absences: '',
            parent_education: '',
            socioeconomic_status: '',
            extracurricular_activities: '',
            study_hours_per_week: '',
            previous_failures: '',
            family_support: '',
            internet_access: '',
            transportation: '',
            health_issues: '',
            behavioral_issues: '',
            academic_goals: ''
        });
    };

    const cancelForm = () => {
        setShowForm(false);
        setEditingStudent(null);
        resetForm();
    };

    return (
        <div className="p-6">
            <div className="flex justify-between items-center mb-6">
                <h1 className="text-2xl font-bold text-gray-900">Gestion des Élèves</h1>
                <button
                    onClick={() => setShowForm(true)}
                    className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors"
                >
                    <i className="fas fa-plus mr-2"></i>
                    Ajouter un élève
                </button>
            </div>

            {/* Filtres */}
            <div className="bg-white rounded-lg shadow p-4 mb-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Recherche
                        </label>
                        <input
                            type="text"
                            name="search"
                            value={filters.search}
                            onChange={handleFilterChange}
                            placeholder="Nom ou niveau..."
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        />
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Niveau
                        </label>
                        <select
                            name="grade_level"
                            value={filters.grade_level}
                            onChange={handleFilterChange}
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        >
                            <option value="">Tous les niveaux</option>
                            <option value="Primaire">Primaire</option>
                            <option value="Collège">Collège</option>
                            <option value="Lycée">Lycée</option>
                        </select>
                    </div>
                    <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                            Niveau de risque
                        </label>
                        <select
                            name="risk_level"
                            value={filters.risk_level}
                            onChange={handleFilterChange}
                            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                        >
                            <option value="">Tous les risques</option>
                            <option value="Faible">Faible</option>
                            <option value="Moyen">Moyen</option>
                            <option value="Élevé">Élevé</option>
                        </select>
                    </div>
                    <div className="flex items-end">
                        <button
                            onClick={loadStudents}
                            className="w-full bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700 transition-colors"
                        >
                            <i className="fas fa-refresh mr-2"></i>
                            Actualiser
                        </button>
                    </div>
                </div>
            </div>

            {/* Formulaire d'ajout/modification */}
            {showForm && (
                <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
                    <h2 className="text-xl font-bold mb-4">
                        {editingStudent ? 'Modifier l\'élève' : 'Ajouter un élève'}
                    </h2>
                    
                    {error && (
                        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                            <p className="text-red-800">{error}</p>
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Nom complet</label>
                            <input
                                type="text"
                                name="name"
                                value={formData.name}
                                onChange={handleFormChange}
                                required
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Âge</label>
                            <input
                                type="number"
                                name="age"
                                value={formData.age}
                                onChange={handleFormChange}
                                required
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Genre</label>
                            <select
                                name="gender"
                                value={formData.gender}
                                onChange={handleFormChange}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="M">Masculin</option>
                                <option value="F">Féminin</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Niveau scolaire</label>
                            <select
                                name="grade_level"
                                value={formData.grade_level}
                                onChange={handleFormChange}
                                required
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="Primaire">Primaire</option>
                                <option value="Collège">Collège</option>
                                <option value="Lycée">Lycée</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Taux de présence (%)</label>
                            <input
                                type="number"
                                name="attendance_rate"
                                value={formData.attendance_rate}
                                onChange={handleFormChange}
                                min="0"
                                max="100"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Moyenne générale</label>
                            <input
                                type="number"
                                name="gpa"
                                value={formData.gpa}
                                onChange={handleFormChange}
                                min="0"
                                max="20"
                                step="0.1"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Absences</label>
                            <input
                                type="number"
                                name="absences"
                                value={formData.absences}
                                onChange={handleFormChange}
                                min="0"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Éducation des parents</label>
                            <select
                                name="parent_education"
                                value={formData.parent_education}
                                onChange={handleFormChange}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="Primaire">Primaire</option>
                                <option value="Secondaire">Secondaire</option>
                                <option value="Supérieur">Supérieur</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Statut socio-économique</label>
                            <select
                                name="socioeconomic_status"
                                value={formData.socioeconomic_status}
                                onChange={handleFormChange}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="Faible">Faible</option>
                                <option value="Moyen">Moyen</option>
                                <option value="Élevé">Élevé</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Activités extra-scolaires</label>
                            <input
                                type="number"
                                name="extracurricular_activities"
                                value={formData.extracurricular_activities}
                                onChange={handleFormChange}
                                min="0"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Heures d'étude/semaine</label>
                            <input
                                type="number"
                                name="study_hours_per_week"
                                value={formData.study_hours_per_week}
                                onChange={handleFormChange}
                                min="0"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Échecs précédents</label>
                            <input
                                type="number"
                                name="previous_failures"
                                value={formData.previous_failures}
                                onChange={handleFormChange}
                                min="0"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Soutien familial</label>
                            <select
                                name="family_support"
                                value={formData.family_support}
                                onChange={handleFormChange}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="Faible">Faible</option>
                                <option value="Moyen">Moyen</option>
                                <option value="Élevé">Élevé</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Accès Internet</label>
                            <select
                                name="internet_access"
                                value={formData.internet_access}
                                onChange={handleFormChange}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="Oui">Oui</option>
                                <option value="Non">Non</option>
                            </select>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-1">Transport</label>
                            <select
                                name="transportation"
                                value={formData.transportation}
                                onChange={handleFormChange}
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                            >
                                <option value="">Sélectionner</option>
                                <option value="Bus">Bus</option>
                                <option value="Voiture">Voiture</option>
                                <option value="Marche">Marche</option>
                                <option value="Vélo">Vélo</option>
                            </select>
                        </div>

                        <div className="md:col-span-2 lg:col-span-3">
                            <label className="block text-sm font-medium text-gray-700 mb-1">Problèmes de santé</label>
                            <textarea
                                name="health_issues"
                                value={formData.health_issues}
                                onChange={handleFormChange}
                                rows="2"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                placeholder="Décrivez les problèmes de santé..."
                            />
                        </div>

                        <div className="md:col-span-2 lg:col-span-3">
                            <label className="block text-sm font-medium text-gray-700 mb-1">Problèmes comportementaux</label>
                            <textarea
                                name="behavioral_issues"
                                value={formData.behavioral_issues}
                                onChange={handleFormChange}
                                rows="2"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                placeholder="Décrivez les problèmes comportementaux..."
                            />
                        </div>

                        <div className="md:col-span-2 lg:col-span-3">
                            <label className="block text-sm font-medium text-gray-700 mb-1">Objectifs académiques</label>
                            <textarea
                                name="academic_goals"
                                value={formData.academic_goals}
                                onChange={handleFormChange}
                                rows="2"
                                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                                placeholder="Décrivez les objectifs académiques..."
                            />
                        </div>

                        <div className="md:col-span-2 lg:col-span-3 flex justify-end space-x-4">
                            <button
                                type="button"
                                onClick={cancelForm}
                                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 transition-colors"
                            >
                                Annuler
                            </button>
                            <button
                                type="submit"
                                disabled={loading}
                                className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition-colors"
                            >
                                {loading ? 'Sauvegarde...' : (editingStudent ? 'Modifier' : 'Ajouter')}
                            </button>
                        </div>
                    </form>
                </div>
            )}

            {/* Liste des élèves */}
            <div className="bg-white rounded-lg shadow overflow-hidden">
                {loading ? (
                    <div className="p-8 text-center">
                        <i className="fas fa-spinner fa-spin text-2xl text-gray-400"></i>
                        <p className="mt-2 text-gray-600">Chargement des élèves...</p>
                    </div>
                ) : (
                    <div className="overflow-x-auto">
                        <table className="min-w-full divide-y divide-gray-200">
                            <thead className="bg-gray-50">
                                <tr>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Élève
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Niveau
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Présence
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Moyenne
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Risque d'abandon
                                    </th>
                                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                        Actions
                                    </th>
                                </tr>
                            </thead>
                            <tbody className="bg-white divide-y divide-gray-200">
                                {filteredStudents.map((student) => (
                                    <tr key={student.id} className="hover:bg-gray-50">
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <div className="flex items-center">
                                                <div className="flex-shrink-0 h-10 w-10">
                                                    <div className="h-10 w-10 rounded-full bg-indigo-100 flex items-center justify-center">
                                                        <i className="fas fa-user text-indigo-600"></i>
                                                    </div>
                                                </div>
                                                <div className="ml-4">
                                                    <div className="text-sm font-medium text-gray-900">
                                                        {student.name}
                                                    </div>
                                                    <div className="text-sm text-gray-500">
                                                        {student.age} ans • {student.gender === 'M' ? 'Masculin' : 'Féminin'}
                                                    </div>
                                                </div>
                                            </div>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                                                {student.grade_level}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                            {student.attendance_rate ? `${student.attendance_rate}%` : 'N/A'}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                            {student.gpa ? student.gpa.toFixed(1) : 'N/A'}
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap">
                                            <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getRiskColor(student.dropout_risk)}`}>
                                                {getRiskLevel(student.dropout_risk)} ({student.dropout_risk ? (student.dropout_risk * 100).toFixed(1) : 0}%)
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                                            <button
                                                onClick={() => handleEdit(student)}
                                                className="text-indigo-600 hover:text-indigo-900 mr-3"
                                            >
                                                <i className="fas fa-edit"></i>
                                            </button>
                                            <button
                                                onClick={() => handleDelete(student.id)}
                                                className="text-red-600 hover:text-red-900"
                                            >
                                                <i className="fas fa-trash"></i>
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}
            </div>

            {!loading && filteredStudents.length === 0 && (
                <div className="text-center py-8">
                    <i className="fas fa-users text-4xl text-gray-300 mb-4"></i>
                    <p className="text-gray-500">Aucun élève trouvé</p>
                </div>
            )}
        </div>
    );
};

export default StudentsManagement;

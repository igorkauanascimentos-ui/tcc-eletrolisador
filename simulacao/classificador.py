"""Os 3 classificadores: SVM (RBF), floresta aleatória e regra simples por limiar.

SVM e floresta preveem o tipo da janela (5 classes). A decisão do módulo é "nocivo" quando o
tipo previsto é 1 ou 4 e o ripple medido passa do limite de dano. A regra por limiar decide
direto: frequência dominante perto de 10 kHz e amplitude acima de um limite ajustado no treino.
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import GridSearchCV, GroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from . import config as C

NOCIVAS = np.array(C.CLASSES_NOCIVAS)
IDX_AMP, IDX_FDOM = 0, 2


def treinar_svm(X, y, semente: int, grupos=None):
    """SVM com kernel RBF. Com `grupos` (faixa de potência de cada janela), a validação cruzada
    deixa grupos inteiros de fora, o que escolhe C e gamma pensando em faixas não vistas."""
    pipe = make_pipeline(StandardScaler(), SVC(kernel="rbf"))
    grade = {"svc__C": list(C.GRADE_SVM_C), "svc__gamma": list(C.GRADE_SVM_GAMMA)}
    if grupos is None:
        cv = StratifiedKFold(C.CV_FOLDS, shuffle=True, random_state=semente)
        gs = GridSearchCV(pipe, grade, cv=cv, n_jobs=-1)
        gs.fit(X, y)
    else:
        cv = GroupKFold(n_splits=min(C.CV_FOLDS, len(np.unique(grupos))))
        gs = GridSearchCV(pipe, grade, cv=cv, n_jobs=-1)
        gs.fit(X, y, groups=grupos)
    return gs.best_estimator_


def treinar_floresta(X, y, semente: int):
    return RandomForestClassifier(n_estimators=C.RF_ARVORES, random_state=semente, n_jobs=-1).fit(X, y)


class Regra:
    """Detector simples por limiar, com o limite de amplitude ajustado no treino."""

    def __init__(self):
        self.limite = None

    def _perto_de_10k(self, X):
        f0 = C.F_CHAVEAMENTO_HZ
        return np.abs(X[:, IDX_FDOM] - f0) <= C.FREQ_TOL_REGRA * f0

    def fit(self, X, nocivo):
        perto = self._perto_de_10k(X)
        candidatos = np.unique(np.quantile(X[:, IDX_AMP], np.linspace(0.01, 0.99, 99)))
        melhor, melhor_f1 = candidatos[0], -1.0
        for lim in candidatos:
            pred = perto & (X[:, IDX_AMP] >= lim)
            f1 = f1_score(nocivo, pred, zero_division=0)
            if f1 > melhor_f1:
                melhor, melhor_f1 = lim, f1
        self.limite = float(melhor)
        return self

    def predict_nocivo(self, X):
        return self._perto_de_10k(X) & (X[:, IDX_AMP] >= self.limite)


IDX_RMS, IDX_E_ALTA = 1, 8


def amp_alta_freq_estimada(X):
    """Ripple pico a pico estimado da parte acima de 5 kHz, a partir do RMS e da fração de energia.

    Para uma triangular, pico a pico = 2 √3 × RMS. Serve para o sinal misto, em que a amplitude
    total inclui a componente de 120 Hz, que não é a nociva.
    """
    return 2.0 * np.sqrt(3.0) * X[:, IDX_RMS] * np.sqrt(np.clip(X[:, IDX_E_ALTA], 0.0, 1.0))


def prever_nocivo(modelo, X):
    """Decisão 'nocivo' de um classificador de tipo (SVM ou floresta)."""
    return np.isin(modelo.predict(X), NOCIVAS) & (amp_alta_freq_estimada(X) >= C.LIMITE_DANO_PP)


def metricas_binarias(nocivo_real, nocivo_previsto) -> dict:
    return {
        "acuracia": float(accuracy_score(nocivo_real, nocivo_previsto)),
        "precisao": float(precision_score(nocivo_real, nocivo_previsto, zero_division=0)),
        "revocacao": float(recall_score(nocivo_real, nocivo_previsto, zero_division=0)),
        "f1": float(f1_score(nocivo_real, nocivo_previsto, zero_division=0)),
        "n": int(len(nocivo_real)),
        "n_nocivas": int(np.sum(nocivo_real)),
    }

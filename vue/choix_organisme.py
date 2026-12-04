"""
Fenêtre d'accueil – choix de l'organisme :
École, Entreprise, Collectivité
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QRadioButton, QPushButton)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from pathlib import Path
import json
from vue.fenetre_principale import FenetrePrincipale
from modele.choix_chemin_ressources import chemin_ressources
from modele.construction_BDD import ConstructionBDD
from builtins import _


class ChoixOrganisme(QWidget):
    """Fenêtre de choix de l'organisme"""

    def __init__(self):
        super().__init__()
        self.interface()

    def interface(self) -> None:
        """Création de l'interface graphique"""
        #Fenêtre
        self.resize(360,460)
        self.setWindowTitle(_("Piveo"))
        self.setStyleSheet("background-color:white;")
        #Layout principal
        layout=QVBoxLayout()
        layout.setContentsMargins(30,20,30,20)
        layout.setSpacing(12)
        #Titre
        label=QLabel(_("Mode de fonctionnement"))
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color:#2F4F4F;font-weight:bold;font-size:20px;")
        layout.addWidget(label)
        #Boutons radio
        self.radio_collectivite=QRadioButton(_("Collectivité"))
        self.radio_ecole=QRadioButton(_("École"))
        self.radio_entreprise=QRadioButton(_("Entreprise"))
        for radio in (self.radio_collectivite, self.radio_ecole, self.radio_entreprise):
            radio.setStyleSheet("""
                QRadioButton {
                    color: black;
                    font-size: 16px;
                    font-weight: normal;
                }
                QRadioButton:checked {
                    color: #2E7D32;
                    font-weight: 600;
                }
                QRadioButton::indicator:unchecked {
                    width: 14px;
                    height: 14px;
                    border: 1px solid #808080;
                    border-radius: 8px;
                    background-color: white;
                }
                """)
            layout.addWidget(radio)
        self.radio_ecole.setChecked(True)
        # Zone RGPD
         # Texte RGPD
        texte_rgpd = _(
            "<b>Protection des données</b><br><br>"
            "Ce logiciel traite des données personnelles.<br><br>"
            "Son utilisation peut être soumise au Règlement général "
            "sur la protection des données (RGPD).<br><br>"
            "L’utilisation des données s’inscrit dans le cadre "
            "défini par votre établissement scolaire.<br><br>"
        )
        label_rgpd = QLabel(texte_rgpd)
        label_rgpd.setWordWrap(True)
        label_rgpd.setStyleSheet("""
            QLabel {
            color: #404040;
                font-size: 13px;
                color: #595959;
                border: 1px solid #D5D5D5;
                border-radius: 8px;
                padding: 10px;
                background-color: white;
            }
        """)    
        label_rgpd.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        label_rgpd.setMargin(10)
        layout.addWidget(label_rgpd)
        
        #Bouton OK
        bouton=QPushButton(_("OK"))
        bouton.setFixedWidth(70)
        bouton_style = """
            QPushButton {
                background-color: #4F7D52;
                border: 1px solid #6D9270;
                border-radius: 12px;
                padding: 6px 14px;
                color: white;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #709873;
            }
            QPushButton:pressed {
                background-color: #5F8763;
            }
        """
        bouton.setStyleSheet(bouton_style)
        bouton.clicked.connect(self.lancer_piveo)
        layout.addWidget(bouton,alignment=Qt.AlignCenter)
        #Logo
        label_logo=QLabel()
        chemin_logo=chemin_ressources("ressources/fichiers/images/piveo.png")
        pixmap=QPixmap(str(chemin_logo))
        if not pixmap.isNull():
            label_logo.setPixmap(pixmap.scaledToWidth(90,Qt.SmoothTransformation))
        label_logo.setAlignment(Qt.AlignCenter)
        layout.addWidget(label_logo)
        #Application du layout
        self.setLayout(layout)

    def lancer_piveo(self) -> None:
        """Lancé après le clic utilisateur"""
        # chemin des ~/.loval/piveo
        APP_NAME = "piveo"
        USER_BASE = Path.home() / ".local" / APP_NAME
        # récupération du fichier json de configuration
        if self.radio_ecole.isChecked():
            fichier_config = "ConfigEcole.json"
            chemin_CSV = USER_BASE / "fichiers" / "eleves"
        elif self.radio_entreprise.isChecked():
            fichier_config = "ConfigEntreprise.json"
            chemin_CSV = USER_BASE / "fichiers" / "salaries"
        else:
            fichier_config = "ConfigCollectivite.json"
            chemin_CSV = USER_BASE / "fichiers" / "agents"
        # charger la configuration choisie
        try:
            chemin_config = USER_BASE / "configurations_json" / fichier_config
            with open(chemin_config, "r", encoding="utf-8") as f:
                configuration_json = json.load(f)
        except Exception as e:
            print(f"Erreur lors du chargement de la configuration : {e}")
            return
        # Chemin COMPLET vers la base de données
        chemin_bdd = USER_BASE / "BaseDonnees" / configuration_json["BaseDonnees"]
        construction_BDD = ConstructionBDD(chemin_bdd, chemin_CSV)
        # on utilise la connexion de contruction_BDD
        conn = construction_BDD.connexion  
        # Lancement de la fenêtre principale
        self.fenetre_principale = FenetrePrincipale(configuration_json, conn, None)
        self.fenetre_principale.show()
        self.close()
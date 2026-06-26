from model import DisociadorModel
from view import DisociadorView
from controller import DisociadorController

def main():
    # Inicializar el Modelo
    model = DisociadorModel()
    
    # Inicializar la Vista
    view = DisociadorView()
    
    # Inicializar el Controlador que coordina la interacción entre el Modelo y la Vista
    controller = DisociadorController(model, view)
    
    # Iniciar la interfaz gráfica
    view.mainloop()

if __name__ == "__main__":
    main()
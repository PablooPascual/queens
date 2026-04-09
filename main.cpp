#include <iostream>

using namespace std;

bool amenaza(int tablero[100][100], int fila, int col, int n) {
    // revisar columnas arriba
    for (int i = 0; i < fila; i++) {
        if (tablero[i][col] == 1) return true;
    }

    // diagonal "\"
    for (int i = fila-1, j = col-1; i >= 0 && j >= 0; i--, j--) {
        if (tablero[i][j] == 1) return true;
    }

    // diagonal "/"
    for (int i = fila-1, j = col+1; i >= 0 && j < n; i--, j++) {
        if (tablero[i][j] == 1) return true;
    }

    return false;
}
void backtraking(int n, int fila, int tablero[100][100]) {
    if( fila == n ){
        for(int i = 0; i < n; i++){
            for(int j = 0; j < n; j++){
                cout << tablero[i][j] << " ";
            }
            cout << endl;
        }
        cout << endl;
    } else {
        for(int col = 0; col < n; col++){
            tablero[fila][col] = 1;
            if( !amenaza(tablero, fila, col, n)){
                backtraking(n, fila + 1, tablero);
            }
            tablero[fila][col] = 0;
        }
    }

}

int main() {
   cout << "Dime las dimensiones del tablero: " << endl;
    int n;
    cin >> n;

    if (n <= 0 || n > 100) {
        cout << "El valor de n debe estar entre 1 y 100." << endl;
        return 1;
    }

    int tablero[100][100] = {};
    backtraking(n, 0, tablero);
}

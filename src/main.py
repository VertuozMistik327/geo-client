from tkinter import messagebox

from geo_app import GeoApp
from grpc_client import GrpcClient

def main():
    """Entry point for the Geo Client application."""
    try:
        client = GrpcClient('localhost', 50051)
        app = GeoApp(client)
    except Exception as e:
        messagebox.showerror('Application Error', f'Unexpected error: {str(e)}')


if __name__ == '__main__':
    main()

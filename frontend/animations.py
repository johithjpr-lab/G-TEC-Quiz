import streamlit as st
import plotly.graph_objects as go
import numpy as np
from typing import Optional
import time

class QuizAnimations:
    def __init__(self):
        self.animation_state = {}
    
    def show_loading_animation(self):
        """Show 3D loading animation"""
        # Create a 3D rotating cube
        t = np.linspace(0, 10, 50)
        x, y, z = np.cos(t), np.sin(t), t
        
        fig = go.Figure(data=[go.Scatter3d(
            x=x, y=y, z=z,
            mode='lines',
            line=dict(width=6, color='blue')
        )])
        
        fig.update_layout(
            scene=dict(
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                zaxis=dict(visible=False)
            ),
            showlegend=False,
            margin=dict(l=0, r=0, t=0, b=0),
            height=200
        )
        
        return st.plotly_chart(fig, use_container_width=True, key="loading_animation")
    
    def show_result_animation(self, passed: bool):
        """Show 3D result animation"""
        if passed:
            # Create a 3D success animation (rotating sphere)
            u = np.linspace(0, 2 * np.pi, 100)
            v = np.linspace(0, np.pi, 100)
            x = np.outer(np.cos(u), np.sin(v))
            y = np.outer(np.sin(u), np.sin(v))
            z = np.outer(np.ones(np.size(u)), np.cos(v))
            
            fig = go.Figure(data=[go.Surface(
                x=x, y=y, z=z,
                colorscale='greens',
                showscale=False
            )])
        else:
            # Create a 3D improvement animation (pyramid)
            x = [0, 1, 1, 0]
            y = [0, 0, 1, 1]
            z = [0, 0, 0, 0]
            
            fig = go.Figure(data=[go.Mesh3d(
                x=x + [0.5],
                y=y + [0.5],
                z=z + [1],
                color='orange',
                opacity=0.8
            )])
        
        fig.update_layout(
            scene=dict(
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                zaxis=dict(visible=False)
            ),
            showlegend=False,
            margin=dict(l=0, r=0, t=0, b=0),
            height=200
        )
        
        return st.plotly_chart(fig, use_container_width=True, key="result_animation")
    
    def show_progress_spiral(self, progress: float):
        """Show 3D progress spiral"""
        theta = np.linspace(0, progress * 4 * np.pi, 1000)
        z = np.linspace(0, progress * 10, 1000)
        r = z**2 + 1
        x = r * np.sin(theta)
        y = r * np.cos(theta)
        
        
        fig = go.Figure(data=[go.Scatter3d(
            x=x, y=y, z=z,
            mode='lines',
            line=dict(
                width=8,
                color=np.linspace(0, 1, len(x)),
                colorscale='Viridis'
            )
        )])
        
        fig.update_layout(
            scene=dict(
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                zaxis=dict(visible=False)
            ),
            showlegend=False,
            margin=dict(l=0, r=0, t=0, b=0),
            height=150
        )
        
        return st.plotly_chart(fig, use_container_width=True, key="progress_spiral")
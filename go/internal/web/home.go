package web

import (
	"net/http"

	"ordermanagement/internal/model"
)

func (s *Server) home(w http.ResponseWriter, r *http.Request) error {
	summary, err := s.orders.DashboardSummary(r.Context())
	if err != nil {
		return err
	}
	recent, err := s.orders.FindRecent(r.Context())
	if err != nil {
		return err
	}
	return s.render(w, r, "home/index", viewData{
		"Summary":        summary,
		"RecentOrders":   recent,
		"StatusReceived": model.StatusReceived,
	})
}

import api from "./api";
import type { ApiResponse } from "../types/auth";

import type {
  Dispute,
  DisputeCreate,
  DisputeListResponse,
  DisputeQueryParams,
  DisputeStatusUpdate,
  DisputeHistory,
  DisputeResolution,
  DisputeRejection,
  DisputeCommentCreate,
  DisputeHistoryListResponse,
} from "../types/dispute";

export const getDisputes = async (
  params: DisputeQueryParams = {},
): Promise<DisputeListResponse> => {
  const response = await api.get<ApiResponse<DisputeListResponse>>(
    "/disputes/",
    { params },
  );

  return response.data.data;
};

export const getDisputeById = async (
  disputeId: number,
): Promise<Dispute> => {
  const response = await api.get<ApiResponse<Dispute>>(
    `/disputes/${disputeId}`,
  );

  return response.data.data;
};

export const createDispute = async (
  disputeData: DisputeCreate,
): Promise<Dispute> => {
  const response = await api.post<ApiResponse<Dispute>>(
    "/disputes/",
    disputeData,
  );

  return response.data.data;
};

export const updateDisputeStatus = async (
  disputeId: number,
  statusData: DisputeStatusUpdate,
): Promise<Dispute> => {
  const response = await api.patch<ApiResponse<Dispute>>(
    `/disputes/${disputeId}/status`,
    statusData,
  );

  return response.data.data;
};

export const resolveDispute = async (
  disputeId: number,
  resolutionData: DisputeResolution,
): Promise<Dispute> => {
  const response = await api.patch<ApiResponse<Dispute>>(
    `/disputes/${disputeId}/resolve`,
    resolutionData,
  );

  return response.data.data;
};

export const rejectDispute = async (
  disputeId: number,
  rejectionData: DisputeRejection,
): Promise<Dispute> => {
  const response = await api.patch<ApiResponse<Dispute>>(
    `/disputes/${disputeId}/reject`,
    rejectionData,
  );

  return response.data.data;
};

export const addDisputeComment = async (
  disputeId: number,
  commentData: DisputeCommentCreate,
): Promise<DisputeHistory> => {
  const response = await api.post<ApiResponse<DisputeHistory>>(
    `/disputes/${disputeId}/comments`,
    commentData,
  );

  return response.data.data;
};

export const getDisputeHistory = async (
  disputeId: number,
  params: { page?: number; limit?: number } = {},
): Promise<DisputeHistoryListResponse> => {
  const response = await api.get<ApiResponse<DisputeHistoryListResponse>>(
    `/disputes/${disputeId}/history`,
    { params },
  );

  return response.data.data;
};
